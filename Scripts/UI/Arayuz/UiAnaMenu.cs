using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Ana menü (u97): oyun açılınca önce bu ekran gelir, şirket kurulumu (UiKurulum.cs) artık ayrı bir ekran.
    ///  • Ana menü: büyük başlık, ortada dikey düğmeler: Devam et (en yeni kayıt; altında şirket adı ve gün), Kayıtlar / Yeni oyun,
    ///    Tecrübe (rozet panosu, UiRozetPanosu.cs), Ödül duvarı (u189, UiAlbum.cs), Ayarlar, Çıkış. Sol altta kod sürümü.
    ///  • Kayıtlar: 3 yuva alt alta (KayitlariYenile, UiKurulum.cs): dolu yuvada Yükle ve Sil, boş yuvada "+ Yeni oyun".
    ///    "+ Yeni oyun" o yuvayı seçip şirket kurulumu ekranına geçer.
    ///  • Ayarlar: oyuna girmeden değiştirilebilen ayarlar (ses, ekran modu, çözünürlük, arayüz boyutu, grafik kalitesi, kare sınırı).
    ///    Oyun içi Ayarlar penceresindeki (UiAyarlar.cs) aynı PlayerPrefs ayarları; Yazici ile her kare yazılır.
    /// Akış: Ana menü → Kayıtlar → (boş yuva) Şirket kurulumu → oyun. İflastan sonra (Tecrube.PanoyuAc) doğrudan şirket kurulumu açılır,
    /// rozet panosu onun üstünde. Esc alt ekranlarda bir geri gider (GameUI.OnGUI → AnaMenuEscGeri).
    /// Ekranlar kurulum belgesinde (kurulumDoc) kardeş elemanlardır, yalnız biri görünür; görünüm Kurye.uss'te ("anamenu-" sınıfları, u97 bölümü).
    /// u192 "Order Please" giriş ekranı: Blender'da hazırlanan arka plan (akşamüstü sokak, "cover", çok yavaş yakınlaşır) ve 3D logo
    /// (yavaş nefes, arkasında yumuşak parıltı) Resources/UI/AnaMenu/'den (Tools/Blender/ana_menu.py); düğmeler koyu yarı saydam
    /// panelde, altında 6 sn'de bir değişen ipucu kartı, sağ altta son oyunun özeti. Görünüm AnaMenu.uss'te ("am-" sınıfları).
    /// Görseller yoksa "am-gorsel" sınıfı konmaz: eski düz zemin ve yazı logo (ipucu ve son oyun kartı yine görünür).
    /// u196 "cam + pirinç" dili (amCam: görseller ve AnaMenu.uss varsa): üç giriş ekranı da sahnenin üstünde koyu cam panel, ince
    /// pirinç kenar, krem yazı, altın-turuncu vurgu ("gs-" sınıfları; düğmeler GsDugme: "dg" sınıfı almaz, Kurye.uss / HudV2.uss
    /// düğme kuralları karışmaz).
    ///  • Ana menü: düğmeler cam; "Devam et" altın geçişli, sol kenarında şirket renginde ince şerit; ipucu kartının altında süre çizgisi.
    ///  • Kayıtlı oyunlar (KayitKartlariCam; UiKurulum.KayitlariYenile çağırır): arka plan sahnenin bulanık hâli
    ///    (Resources/UI/AnaMenu/arka_bulanik.png; yoksa keskin sahne daha koyu perdeyle). Yuvalar yan yana üç dikey kart: şirket
    ///    renginde bant ve logo dairesi, büyük ad, simgeli gün / kasa / kayıt satırları, "Yükle" ana düğme, "Sil" küçük ikincil;
    ///    boş yuva "+ Yeni şirket kur" davet kartı. Silme / sıfırlama / eski sürüm onayları eskisiyle aynı davranır.
    ///  • Ayarlar: cam panelde solda bölüm listesi (Dil, Şehir, Ses, Ekran, Grafik; amAyarBolum), sağda yalnız seçili bölüm.
    ///    Kontroller aynı Yazici çağrıları (AyarBolumu); görünümleri AnaMenu.uss'te ".gs .gs-ayar" altında (Yazici.SinifliSecim:
    ///    seçili öğe satır içi renk yerine "secili" sınıfı alır). Oyun içi Esc > Ayarlar (UiAyarlar.cs) etkilenmez.
    /// Görseller yoksa (amCam = false) üç ekran da eski düz görünümle, eski kodla kurulur.
    /// u199 hareketli 3D arka plan (AnaMenuKosu.cs): cam temada, ayar açıksa (Ayarlar > Grafik) ana menünün, Kayıtlı oyunlar'ın ve
    /// Ayarlar'ın arkasında scooter'lı kuryenin caddede ilerlediği gerçek zamanlı sahne çizilir. AnaMenuYaz her kare
    /// AnaMenuKosu.Surdur'u çağırır; sahne hazırsa köklere "am-3b" / "gs-3b" sınıfı konur (zemin saydam, statik görsel söner,
    /// alt ekranlarda koyu perde). Sahne kurulamazsa ya da kapalıysa statik görseller (arka.png, arka_bulanik.png) görünür.
    /// Garaj arka planı (UiAnaMenuGaraj.cs): AnaMenuGaraj.Kullan açık ve garaj.png varsa (varsayılan) ana menü, kurulum ekranı ve
    /// ödül duvarıyla aynı garajın önceden render edilmiş kepenkli duvarıyla kurulur (amGaraj; kökte "am-garaj" sınıfı: panel,
    /// ipucu ve son oyun kartı kurulumdaki koyu sıcak cam ve pirinç kenarla). O zaman 3D sokak sahnesi (AnaMenuKosu) hiç kurulmaz,
    /// Kayıtlı oyunlar ve Ayarlar'ın arkasında garajın bulanık hâli (garaj_bulanik.png) olur. Garaj yoksa eski sokak görünümü.
    /// Garajda ana menünün düzeni ayrı (UiAnaMenuSutun.cs, AnaMenu.uss "ag-"): koyu kutu panel yerine kutusuz ince sütun (altın
    /// "Devam et" şirket rozetiyle, gruplu yazı düğmeleri), sol altta yapışkan not ipucu, sağ altta son oyun kartı, açılışta
    /// sırayla belirme, klavyeyle gezinme. Düğmeler, işleri ve metinleri aynı; sokak düzeni (aşağıdaki eski kod) değişmedi.
    /// </summary>
    public partial class GameUI
    {
        enum AnaEkran { Menu, Kayitlar, Kurulum, Ayarlar }

        AnaEkran anaEkran = AnaEkran.Menu;
        VisualElement amMenu, amKayit, amAyar;
        KurVurgu amDevam;
        Button amTecrube, amOdul;
        Label amHata, amKayitHata;
        Yazici ay;   // ayarlar ekranının içeriği
        // u192: giriş ekranı görselleri ve canlandırma
        VisualElement amArka, amLogoKap, amLogoResim, amLogoParilti, amIpucu, amSon, amSonSerit;
        Label amIpucuYazi, amIpucuNo, amSonAd, amSonAlt;
        int amIpucuSira;
        float amIpucuZaman;
        bool amIpucuUst, amSonDar;
        string amSonImza;
        // u196: cam + pirinç dili (görseller varsa) ve Ayarlar'ın bölüm listesi
        bool amCam;
        VisualElement amDevamSerit, amIpucuSure;
        Color amDevamSeritRenk;
        ScrollView amAyarKaydir;
        readonly List<Button> amSekmeler = new List<Button>();
        static int amAyarBolum;   // statik: dil ya da arayüz görünümü değişince ekran yeniden kurulur, seçili bölüm kalsın
        // u199: 3D arka plan açıkken sönen statik görseller ve koyulaşan perdeler (alt ekranlar)
        readonly List<VisualElement> gsArkalar = new List<VisualElement>(), gsKarartlar = new List<VisualElement>(), gsKokler = new List<VisualElement>();
        bool am3B;
        const int AmAyarBolumSayisi = 6;   // Dil, Şehir, Ses, Ekran, Grafik, Klavye (UiAyarlarKlavye.cs)

        readonly List<Vector2Int> amCozunurlukler = new List<Vector2Int>();
        readonly List<string> amCozunurlukAdlari = new List<string>();
        readonly List<string> amKaliteAdlari = new List<string>();
        string[] amKareAdlari;

        static string[] _EkranModuAdlari_d; static int _EkranModuAdlari_s;   // u165: dil metni: oyun başında kurulur (Dil.Kur)
        static string[] EkranModuAdlari => Dil.Kur(ref _EkranModuAdlari_d, ref _EkranModuAdlari_s, () => new string[] { Dil.L("Tam ekran"), Dil.L("Pencereli tam ekran"), Dil.L("Pencere") });
        static readonly FullScreenMode[] EkranModlari = { FullScreenMode.ExclusiveFullScreen, FullScreenMode.FullScreenWindow, FullScreenMode.Windowed };

        // u192: giriş ekranındaki ipuçları (oyundaki gerçek kurallar; 6 sn'de bir sıradaki, karta tıklayınca hemen)
        static string[] _AmIpuclari_d; static int _AmIpuclari_s;
        static string[] AmIpuclari => Dil.Kur(ref _AmIpuclari_d, ref _AmIpuclari_s, () => new string[] {
            Dil.L("Öğle (12:00–14:00) ve akşam (18:00–21:00) yoğunluğundan önce yeterince kurye çevrimiçi olsun: bekleyen sipariş iptal olur."),
            Dil.L("Kötü hava sipariş getirir: yağmurda siparişler artar ama kuryeler yavaşlar."),
            Dil.L("İptal edilen sipariş 1 yıldız sayılır: itibar son iki haftanın müşteri puanıdır."),
            Dil.L("Çok kurye alırsan iş başına düşen kazanç azalır; az kazanan, yorgun kuryeler ayrılabilir."),
            Dil.L("Rakip fiyat savaşı başlatabilir; görmezden gelirsen o bölgedeki sadakat kalıcı düşer."),
            Dil.L("Kasada yedek tut: faturalar ve vergi gelir; kasa eksiye düşer ve toparlanmazsa iflas edersin."),
            Dil.L("İflas her şeyin sonu değil: tecrübe puanı kazanırsın, Tecrübe'den kalıcı rozetler alırsın."),
            Dil.L("Her pazartesi 6 hedef gelir; tamamladığın hedefin ödülü hemen kasana girer."),
        });
        const float AmIpucuSn = 6f;

        // ------------------------------------------------------------------ kurulum (KurulumKokKur'dan bir kez)

        /// <summary>
        /// u245 deneme: toon menüde bütün yazılar el yazısı (Comic Relief): kalın yazılar (Inter SemiBold satır içi) Comic Relief
        /// Bold'a, diğerleri Regular'a. Dilde bu harfler yoksa (Japonca, Çince, Korece, Arapça) dokunulmaz.
        /// </summary>
        static void AmToonYaziUygula(VisualElement kok)
        {
            var normal = AnaMenuGorselleri.ToonYazi;
            var kalin = AnaMenuGorselleri.ToonYaziKalin;
            if (normal == null) return;
            var interKalin = UITheme.UIFontBold;
            kok.style.unityFontDefinition = new StyleFontDefinition(FontDefinition.FromFont(normal));
            kok.Query<TextElement>().ForEach(t =>
            {
                var f = t.style.unityFontDefinition.value.font;
                if (f == null || f == normal || f == kalin) return;   // miras alıyor ya da zaten el yazısı
                t.style.unityFontDefinition = new StyleFontDefinition(FontDefinition.FromFont(interKalin != null && f == interKalin ? kalin : normal));
            });
        }

        void AnaMenuKur(VisualElement root)
        {
            // 1) Ana menü
            amMenu = U.El(root, "kurulum-zemin", "anamenu-zemin");
            // u192: giriş ekranı görselleri (yoksa eski düz görünüm) ve stili (AnaMenu.uss; Kurye.uss'e ek, yalnız bu ekranda)
            var amStil = AnaMenuGorselleri.Stil;
            if (amStil != null) amMenu.styleSheets.Add(amStil);
            var arkaDoku = AnaMenuGorselleri.Arka;
            var logoDoku = AnaMenuGorselleri.Logo;
            amGaraj = AnaMenuGaraj.Aktif;   // garaj arka planı (UiAnaMenuGaraj.cs); yoksa eski sokak
            bool gorsel = amGaraj || arkaDoku != null;
            amCam = gorsel && amStil != null;   // u196
            amMenu.EnableInClassList("am-gorsel", gorsel);
            amMenu.EnableInClassList("am-duz", !gorsel);
            amMenu.EnableInClassList("gs", amCam);
            amMenu.EnableInClassList("am-garaj", amGaraj);
            // u245 deneme: toon garajda menü de düz renkli / el yazılı (AnaMenuToon.uss)
            bool toonMenu = amGaraj && AnaMenuGaraj.ToonEtkin && AnaMenuGorselleri.ToonStil != null;
            if (toonMenu) amMenu.styleSheets.Add(AnaMenuGorselleri.ToonStil);
            amMenu.EnableInClassList("am-toon", toonMenu);
            amArka = null;
            if (amGaraj)
            {
                AmgKur(amMenu);
                U.Gecirgen(amMenu, "am-karart");
            }
            else if (arkaDoku != null)
            {
                amArka = U.Gecirgen(amMenu, "am-arka");
                amArka.style.backgroundImage = new StyleBackground(arkaDoku);
                U.Gecirgen(amMenu, "am-karart");
            }
            // Garajda yeni düzen (UiAnaMenuSutun.cs: kutusuz sütun, yapışkan not ipucu, son oyun kartı); yoksa eski sokak düzeni
            Label isitYazi;
            if (amGaraj)
            {
                isitYazi = AgMenuKur(logoDoku);
                if (toonMenu)
                {
                    AmToonYaziUygula(amMenu);
                    var tm = amMenu;
                    amMenu.schedule.Execute(() => AmToonYaziUygula(tm)).Every(1000);   // sonradan kurulan yazılar (ipucu, son oyun) da
                }
            }
            else
            {
                kurSeritler.Add(U.Gecirgen(amMenu, "kurulum-serit"));
                var orta = U.Gecirgen(amMenu, "anamenu-orta");
                amLogoKap = amLogoResim = amLogoParilti = null;
                if (logoDoku != null)
                {
                    amLogoKap = U.Gecirgen(orta, "am-logo-kap");
                    amLogoParilti = U.Gecirgen(amLogoKap, "am-logo-parilti");
                    amLogoParilti.style.backgroundImage = new StyleBackground(AnaMenuGorselleri.Parilti);
                    amLogoResim = U.Gecirgen(amLogoKap, "am-logo");
                    amLogoResim.style.backgroundImage = new StyleBackground(logoDoku);
                }
                else
                {
                    U.Kalin(orta, "ORDER", "anamenu-logo-ust");     // dil:yok (oyunun adı)
                    U.Kalin(orta, "PLEASE!", "anamenu-logo");       // dil:yok
                }
                U.Yazi(orta, Dil.L("Kendi kurye şirketini kur, faturaları öde, şehrin en büyüğü ol."), "anamenu-slogan");
                amHata = U.Yazi(orta, "", "kurulum-hata", "anamenu-hata");
                var panel = U.El(orta, "am-panel");
                U.Gecirgen(panel, "am-panel-cizgi");   // u196: panelin üst kenarında kısa altın çizgi (yalnız görsellerle görünür)
                var liste = U.El(panel, "anamenu-liste");
                // u196: düğmelerin sırası ve işleri aynı; görünüm cam temada GsDugme (AmDugme), düz görünümde eski "dg"
                amDevamSerit = null;
                amDevam = amCam ? AmDevamKur(liste)
                                : KurVurguDugme(liste, Dil.L("Devam et"), "", AnaMenuDevam, false, "kurulum-dg", "anamenu-dg", "anamenu-devam");
                AmDugme(liste, Dil.L("Kayıtlar / Yeni oyun"), () => { if (MasaTikSerbest()) AnaEkranaGec(AnaEkran.Kayitlar); });
                amTecrube = AmDugme(liste, Dil.L("Tecrübe"), () =>
                {
                    if (!MasaTikSerbest()) return;
                    panoAcik = true;
                    panoSifirlaOnay = false;
                });
                // u189: ödül duvarı (Ustalık albümü; en son oynanan yuvanınki, tecrübe düğmesi gibi)
                amOdul = AmDugme(liste, Dil.L("Ödül duvarı"), () => { if (MasaTikSerbest()) OdulDuvariAc(); });
                AmDugme(liste, Dil.L("Ayarlar"), () => { if (MasaTikSerbest()) AnaEkranaGec(AnaEkran.Ayarlar); });
                AmDugme(liste, Dil.L("Çıkış"), () => { if (MasaTikSerbest()) OyundanCik(); }, true);
                // u146: ilk açılışta (önbellek boş) bina modelleri menüdeyken hazırlanır: ilerleme menünün altında
                isitYazi = U.Yazi(orta, "", "anamenu-isitma");
                // u192: ipucu kartı (6 sn'de bir sıradaki; tıklayınca hemen, fare üstündeyken durur)
                amIpucu = U.El(orta, "am-ipucu");
                AmIpucuIcerikKur();

                // Sol altta kısa sürüm ("2026-12-10 u191"; açıklaması hata raporunda), sağ altta son oyunun özeti
                U.Yazi(amMenu, "Order Please · " + KisaSurum(DebugReport.CodeVersion), "anamenu-surum");   // dil:yok
                amSon = U.Gecirgen(amMenu, "am-son");
                amSonSerit = U.Gecirgen(amSon, "am-son-serit");
                var sonYazilar = U.Gecirgen(amSon, "am-son-yazilar");
                U.Kalin(sonYazilar, Dil.L("SON OYUN"), "am-son-etiket");
                amSonAd = U.Kalin(sonYazilar, "", "am-son-ad");
                amSonAlt = U.Yazi(sonYazilar, "", "am-son-alt");
                amSonImza = null;
                U.Goster(amSon, false);
            }
            // u142: oyuncu menüdeyken şehir kurulumunun bir kısmı önceden: bina tasarımları karede ~3 ms okunur, çevre
            // modellerinin hesabı arka planda (AtolyeUretici.OnIsitAdim). "Devam et" ya da yeni oyunda açılış o kadar kısalır.
            bool onIsitBitti = false;
            amMenu.schedule.Execute(() => { if (!onIsitBitti) onIsitBitti = AtolyeUretici.OnIsitAdim(3.0); })
                  .StartingIn(300).Every(0).Until(() => onIsitBitti);
            // u146: ilk açılışta hazırlanan bina modellerinin ilerlemesi (yazı iki düzende de sütunun altında)
            amMenu.schedule.Execute(() =>
            {
                bool sur = AtolyeUretici.IsitmaSuruyor && AtolyeUretici.IsitmaHesaplanan > 0;
                U.Metin(isitYazi, sur ? Dil.F("İlk açılış: şehir modelleri hazırlanıyor… %{0:0} (beklemeden de başlayabilirsin)", AtolyeUretici.IsitmaIlerleme * 100f) : "");
            }).StartingIn(500).Every(250);
            amMenu.RegisterCallback<GeometryChangedEvent>(_ => AmBoyutla());
            amMenu.schedule.Execute(AnaMenuCanlandir).Every(33);

            // 2) Kayıtlar
            gsArkalar.Clear(); gsKarartlar.Clear(); gsKokler.Clear();
            am3B = false;
            amSekmeler.Clear();
            amAyarKaydir = null;
            // KANCA (UiKayitlarSahne.cs): sahne görselleri varsa Kayıtlı oyunlar ekranı garajın klips panolu duvarıyla kurulur
            // (amKayit, amKayitHata, kurKayitKap orada dolar); yoksa aşağıdaki cam kartlı / düz ekran aynen.
            if (KysEkranKur(root)) { }
            else if (amCam)
            {
                // u196: bulanık sahnenin üstünde cam kartlar (liste KayitKartlariCam'da)
                amKayit = GsEkranKur(root, Dil.L("ORDER PLEASE · KAYITLAR"), Dil.L("Kayıtlı oyunlar"),
                                     Dil.L("Bir kaydı yükle ya da boş bir yuvada yeni şirket kur. Oyun her gece kendini o yuvaya kaydeder."));
                var kayitGovde = KurKaydir(amKayit, "gs-govde");
                amKayitHata = U.Yazi(kayitGovde, "", "gs-hata");
                kurKayitKap = U.El(kayitGovde, "gs-kayitlar");
            }
            else
            {
                amKayit = U.El(root, "kurulum-zemin", "anamenu-ekran");
                kurSeritler.Add(U.Gecirgen(amKayit, "kurulum-serit"));
                EkranUstKur(amKayit, Dil.L("ORDER PLEASE · KAYITLAR"), Dil.L("Kayıtlı oyunlar"),
                            Dil.L("Bir kaydı yükle ya da boş bir yuvada yeni şirket kur. Oyun her gece kendini o yuvaya kaydeder."));
                var kayitGovde = KurKaydir(amKayit, "anamenu-govde");
                amKayitHata = U.Yazi(kayitGovde, "", "kurulum-hata");
                kurKayitKap = U.El(kayitGovde, "kurulum-kayitlar", "anamenu-kayitlar");
            }
            kurKayitImza = null;   // liste yeni kapta yeniden kurulsun

            // 3) Ayarlar
            // [kanca: UiAyarlarSahne.cs] atölye sahnesi varsa Ayarlar'ı o kurar (amAyar, amSekmeler, amAyarKaydir, ay); yoksa eskisi
            if (amCam && AysKur(root)) { }
            else if (amCam)
            {
                // u196: cam panel; solda bölüm listesi, sağda seçili bölümün ayarları (AyarBolumu)
                amAyar = GsEkranKur(root, Dil.L("ORDER PLEASE · AYARLAR"), Dil.L("Ayarlar"),
                                    Dil.L("Bu bilgisayarda kalıcı. Oyun sırasında Esc > Ayarlar'da daha fazla ayar var."));
                var ayarPanel = U.El(amAyar, "gs-kart", "gs-ayar-panel");
                var sekmeler = U.El(ayarPanel, "gs-sekmeler");
                U.Kalin(sekmeler, BuyukHarf(Dil.L("Ayarlar")), "gs-sekme-baslik");
                string[] bolumAdlari = { Dil.L("Dil"), Dil.L("Şehir"), Dil.L("Ses"), Dil.L("Ekran"), Dil.L("Grafik"), Dil.L("Klavye") };
                for (int i = 0; i < AmAyarBolumSayisi; i++)
                {
                    int k = i;
                    var sekme = GsDugme(sekmeler, bolumAdlari[i], () =>
                    {
                        amAyarBolum = k;
                        if (amAyarKaydir != null) amAyarKaydir.scrollOffset = Vector2.zero;
                    }, "gs-sekme");
                    U.Gecirgen(sekme, "gs-sekme-isaret");
                    amSekmeler.Add(sekme);
                }
                amAyarBolum = Mathf.Clamp(amAyarBolum, 0, AmAyarBolumSayisi - 1);
                amAyarKaydir = KurKaydir(ayarPanel, "gs-ayar-govde");
                ay = new Yazici(this, U.El(amAyarKaydir, "gs-ayar")) { SinifliSecim = true };
            }
            else
            {
                amAyar = U.El(root, "kurulum-zemin", "anamenu-ekran");
                kurSeritler.Add(U.Gecirgen(amAyar, "kurulum-serit"));
                EkranUstKur(amAyar, Dil.L("ORDER PLEASE · AYARLAR"), Dil.L("Ayarlar"),
                            Dil.L("Bu bilgisayarda kalıcı. Oyun sırasında Esc > Ayarlar'da daha fazla ayar var."));
                var ayarGovde = KurKaydir(amAyar, "anamenu-govde");
                var kart = U.El(ayarGovde, "kurulum-kutu", "anamenu-ayar-kart");
                ay = new Yazici(this, kart);
            }

            amKaliteAdlari.Clear();
            amKaliteAdlari.Add(Dil.L("Otomatik"));
            amKaliteAdlari.AddRange(GrafikKalitesi.Adlar);
            amKareAdlari = new[] { "30", "60", Dil.F("Ekran ({0})", GrafikKalitesi.EkranHz), Dil.L("Sınırsız") };
            amCozunurlukler.Clear();
            amCozunurlukAdlari.Clear();
        }

        /// <summary>Alt ekranların üst satırı: geri düğmesi, küçük etiket, başlık ve kısa açıklama.</summary>
        void EkranUstKur(VisualElement ekran, string etiket, string baslik, string aciklama)
        {
            var ust = U.El(ekran, "kurulum-ust", "anamenu-ust");
            U.Dugme(ust, Dil.L("← Ana menü"), () => AnaEkranaGec(AnaEkran.Menu), "anamenu-geri");
            var yazilar = U.Gecirgen(ust, "kurulum-ust-yazilar");
            U.Kalin(yazilar, etiket, "masa-etiket", "kurulum-ust-etiket");
            U.Kalin(yazilar, baslik, "kurulum-baslik");
            if (!string.IsNullOrEmpty(aciklama)) U.Yazi(yazilar, aciklama, "kurulum-hikaye");
        }

        // ------------------------------------------------------------------ u196: cam + pirinç dili (yardımcılar)

        /// <summary>
        /// Cam temalı düğme (AnaMenu.uss, "Button.gs-dg"): U.Dugme gibi (odak almaz, tıklama üst elemana geçmez) ama "dg" sınıfı
        /// yok: Kurye.uss ve HudV2.uss'in düğme kuralları (beyaz zemin, kalın mürekkep kenar) uygulanmaz. İçindeki "gs-dg-isilti"
        /// üstüne gelince beliren sıcak parıltı. Sınıflar: gs-ana (altın), gs-kucuk, gs-tehlike, gs-sessiz…
        /// </summary>
        static Button GsDugme(VisualElement ust, string metin, System.Action tik, params string[] siniflar)
        {
            var b = new Button(tik) { text = metin ?? "" };
            b.AddToClassList("gs-dg");
            foreach (var s in siniflar) if (!string.IsNullOrEmpty(s)) b.AddToClassList(s);
            b.focusable = false;
            b.RegisterCallback<ClickEvent>(e => e.StopPropagation());
            U.Kalinlastir(b);
            var isilti = U.Gecirgen(b, "gs-dg-isilti");
            isilti.style.backgroundImage = new StyleBackground(AnaMenuGorselleri.Parilti);
            ust?.Add(b);
            return b;
        }

        /// <summary>Altın geçişli ana düğme ("Devam et", "Yükle"): zemini koddan üretilen dikey geçiş dokusu.</summary>
        static Button GsAnaDugme(VisualElement ust, string metin, System.Action tik, params string[] siniflar)
        {
            var b = GsDugme(ust, metin, tik, siniflar);
            b.AddToClassList("gs-ana");
            b.style.backgroundImage = new StyleBackground(AnaMenuGorselleri.AltinGecis);
            return b;
        }

        /// <summary>Ana menü düğmesi: cam temada Button.gs-dg.am-dg, düz görünümde eski Button.dg.anamenu-dg. cikis: daha sessiz, üstünde boşluk.</summary>
        Button AmDugme(VisualElement ust, string metin, System.Action tik, bool cikis = false)
        {
            if (amCam) return GsDugme(ust, metin, tik, "am-dg", cikis ? "am-cikis" : null, cikis ? "gs-sessiz" : null);
            return U.Dugme(ust, metin, tik, "anamenu-dg", cikis ? "anamenu-cikis" : null);
        }

        /// <summary>
        /// Cam temada "Devam et": altın geçişli büyük düğme, altında şirket adı ve gün; sol kenarında son oyunun şirket renginde
        /// ince şerit (AnaMenuYaz boyar). Şirket rengine boyanan düğmelerden (kurVurgular) değildir.
        /// </summary>
        KurVurgu AmDevamKur(VisualElement ust)
        {
            var b = GsAnaDugme(ust, "", AnaMenuDevam, "am-dg", "am-devam");
            amDevamSerit = U.Gecirgen(b, "am-devam-serit");
            amDevamSeritRenk = default;
            var v = new KurVurgu { d = b };
            v.yazi = U.Kalin(b, Dil.L("Devam et"), "gs-dg-yazi");
            v.alt = U.Yazi(b, "", "gs-dg-alt");
            return v;
        }

        /// <summary>
        /// Cam temalı alt ekranın kökü: sahnenin bulanık hâli (yoksa keskin sahne, daha koyu perde), üstte "← Ana menü", küçük
        /// etiket, başlık ve açıklama. İçerik (kaydırılan gövde ya da panel) çağıranda eklenir.
        /// </summary>
        VisualElement GsEkranKur(VisualElement root, string etiket, string baslik, string aciklama)
        {
            var ekran = U.El(root, "gs-zemin", "gs");
            var stil = AnaMenuGorselleri.Stil;
            if (stil != null) ekran.styleSheets.Add(stil);
            // garajda garajın bulanık hâli (yoksa keskin garaj, koyu perdeyle), sokakta sokağınki
            var bulanik = amGaraj ? AnaMenuGaraj.Bulanik : AnaMenuGorselleri.ArkaBulanik;
            var arka = U.Gecirgen(ekran, "gs-arka");
            arka.style.backgroundImage = new StyleBackground(bulanik != null ? bulanik : (amGaraj ? AnaMenuGaraj.Sahne : AnaMenuGorselleri.Arka));
            var karart = U.Gecirgen(ekran, "gs-karart");
            karart.EnableInClassList("keskin", bulanik == null);
            gsKokler.Add(ekran); gsArkalar.Add(arka); gsKarartlar.Add(karart);   // u199: 3D arka plan açılınca (Am3BUygula)
            var ust = U.El(ekran, "gs-ust");
            GsDugme(ust, Dil.L("← Ana menü"), () => AnaEkranaGec(AnaEkran.Menu), "gs-geri");
            var yazilar = U.Gecirgen(ust, "gs-ust-yazilar");
            U.Kalin(yazilar, etiket, "gs-ust-etiket");
            U.Kalin(yazilar, baslik, "gs-baslik");
            if (!string.IsNullOrEmpty(aciklama)) U.Yazi(yazilar, aciklama, "gs-aciklama");
            return ekran;
        }

        /// <summary>Kayıt kartındaki simgeli bilgi satırı (simge + yazı); yazıyı döndürür. ek: "soluk", "altin", "eksi".</summary>
        static Label GsBilgi(VisualElement ust, Icons.Kind simge, string metin, string ek = null)
        {
            var s = U.Gecirgen(ust, "gs-bilgi");
            U.Simge(s, simge, Color.white, 0f, "gs-bilgi-simge");
            return U.Yazi(s, metin, "gs-bilgi-yazi", ek);
        }

        /// <summary>u98'deki YuvaTecrubesi'nin cam temalı hâli: yuvanın tecrübe puanı ve "Rozetler" düğmesi. Tecrübe yoksa çizmez (false).</summary>
        bool GsTecrube(VisualElement ust, int slot)
        {
            var t = Tecrube.Oku(slot);
            if (t == null || (t.puan <= 0 && t.toplamPuan <= 0)) return false;
            var s = U.Gecirgen(ust, "gs-bilgi");
            U.Simge(s, Icons.Kind.Star, Color.white, 0f, "gs-bilgi-simge");
            U.Kalin(s, Dil.F("{0} tecrübe", t.puan), "gs-bilgi-yazi", "altin");
            GsDugme(s, Dil.L("Rozetler"), () =>
            {
                if (!MasaTikSerbest()) return;
                Tecrube.YuvayaGec(slot);
                panoAcik = true;
                panoSifirlaOnay = false;
            }, "gs-kucuk", "gs-rozetler");
            return true;
        }

        /// <summary>
        /// u196: Kayıtlı oyunlar, cam temada (UiKurulum.KayitlariYenile'den; kap temizlenmiş, imza değişmiş): yuvalar yan yana üç
        /// dikey kart. Dolu yuva: üstte şirket renginde bant (yuva numarası, en yeni kayıtta "SON OYUN"), banda binen logo dairesi
        /// (şirketin arması: UiArma), büyük ad, simgeli satırlar (gün ve oyun tarihi · kasa · kayıt zamanı · tecrübe),
        /// altta "Yükle" (altın) ve küçük "Sil". Davranış eski listeyle aynı: eski sürüm kaydında önce uyarı, sonra "Yine de aç";
        /// Sil → onay → kayıt + tecrübe silinir; boş yuvada yeni şirket (o yuvaya) ve kalan tecrübeyi sıfırlama.
        /// </summary>
        void KayitKartlariCam()
        {
            if (KysKartlar()) return;   // KANCA (UiKayitlarSahne.cs): sahne kuruluysa kartlar kâğıtların üstünde
            int enYeni = EnYeniYuva();
            for (int i = 0; i < SaveSystem.SlotCount; i++)
            {
                int slot = i;
                var sd = slotSaves[i];
                if (sd == null) { BosYuvaKartiCam(slot); continue; }
                bool eski = SaveSystem.IsOld(sd);
                string ad = string.IsNullOrEmpty(sd.companyName) ? "?" : sd.companyName;
                Color ana = U.A(sd.primary, 1f), ikinci = U.A(sd.secondary, 1f);

                var kart = U.El(kurKayitKap, "gs-kart", "gs-kayit");
                kart.EnableInClassList("son", i == enYeni);
                var bant = U.Gecirgen(kart, "gs-kayit-bant");
                U.Zemin(bant, ana);
                U.Renk(U.Kalin(bant, BuyukHarf(Dil.F("{0}. yuva", i + 1)), "gs-kayit-yuva"), ikinci);
                if (i == enYeni) U.Kalin(bant, Dil.L("SON OYUN"), "gs-rozet");
                var logo = UiArma.Kur(kart, "gs-kayit-logo");   // kaydın kendi arması (CompanyProfile değil)
                logo.pickingMode = PickingMode.Ignore;
                UiArma.Boya(logo, ArmaVeri.Kayittan(sd, ana, ikinci));
                U.Kalin(kart, ad, "gs-kayit-ad");
                if (eski) U.Kalin(kart, Dil.L("ESKİ SÜRÜM"), "gs-rozet", "uyari", "orta");

                var bilgiler = U.Gecirgen(kart, "gs-kayit-bilgiler");
                GsBilgi(bilgiler, Icons.Kind.Calendar, Dil.F("{0}. gün", sd.companyDay) + " · " + KayitTarihi(sd));   // dil:yok (ayraç)
                bool ekside = sd.economy != null && sd.economy.money < 0;
                U.Kalinlastir(GsBilgi(bilgiler, Icons.Kind.Coins, sd.economy != null ? Ft(sd.economy.money) : "?", ekside ? "eksi" : "altin"));
                GsBilgi(bilgiler, Icons.Kind.Save, Dil.F("{0}. yuva · kaydedildi: {1}", i + 1, sd.savedAt), "soluk");
                GsTecrube(bilgiler, slot);   // u98
                if (confirmOldSlot == i)
                    U.Yazi(kart, Dil.L("Bu kayıt oyunun eski bir sürümünden: o zamandan beri şehir planı ve bazı kurallar değişti. Açılır ama dükkanlar ve kuryeler ") +
                                 Dil.L("yanlış yerde çıkabilir, denge tutmayabilir. Yeni oyun önerilir; yine de açmak için \"Yine de aç\"a bas."),
                           "gs-uyari-yazi");

                U.Gecirgen(kart, "gs-esnek");
                var alt = U.Gecirgen(kart, "gs-kayit-alt");
                if (confirmDeleteSlot == i)
                {
                    var tv = Tecrube.Oku(slot);
                    U.Yazi(alt, tv != null && (tv.puan > 0 || tv.toplamPuan > 0)
                        ? Dil.F("Kayıt ve bu yuvanın tecrübesi ({0} puan, rozetler) silinsin mi?", tv.puan) : Dil.L("Bu kayıt silinsin mi?"), "gs-soru");
                    var onay = U.Gecirgen(alt, "gs-kayit-onay");
                    GsDugme(onay, Dil.L("Evet, sil"), () =>
                    {
                        if (!MasaTikSerbest()) return;   // "Sil"in çift tıkı onayı da geçmesin
                        deferred = () =>
                        {
                            SaveSystem.DeleteSlot(slot);
                            Tecrube.YuvayiSifirla(slot);   // u98: "Sil" yuvayı tamamen sıfırlar (kayıt + tecrübe + rozetler)
                            kurKayitImza = null;
                            confirmDeleteSlot = -1;
                            newGameSlot = -1;
                            setupSaveChecked = false;
                        };
                    }, "gs-kucuk", "gs-tehlike", "dolu");
                    GsDugme(onay, Dil.L("Vazgeç"), () => confirmDeleteSlot = -1, "gs-kucuk");
                }
                else
                {
                    bool sor = eski && confirmOldSlot != slot;
                    GsAnaDugme(alt, sor || !eski ? Dil.L("Yükle") : Dil.L("Yine de aç"), () =>
                    {
                        if (!MasaTikSerbest()) return;   // eski kayıtta "Yükle"nin çift tıkı "Yine de aç" sayılmasın
                        if (sor) { confirmOldSlot = slot; return; }
                        deferred = () => YuklemePerdesi.Baslat(() =>   // u143: yükleme ekranı
                        {
                            confirmOldSlot = -1;
                            SaveSystem.Slot = slot;
                            if (!GameBootstrap.I.LoadGame()) setupSaveChecked = false;
                        }, PerdeSirketi(slotSaves[slot]));
                    }, "gs-yukle");
                    GsDugme(alt, Dil.L("Sil"), () => { if (MasaTikSerbest()) confirmDeleteSlot = slot; }, "gs-kucuk", "gs-tehlike");
                }
            }
        }

        /// <summary>Boş yuva: "+ Yeni şirket kur" davet kartı (yeni oyun bu yuvaya kaydedilir). Kaydı gitmiş ama tecrübesi kalan yuvada puan, Rozetler ve Sıfırla.</summary>
        void BosYuvaKartiCam(int slot)
        {
            var kart = U.El(kurKayitKap, "gs-kart", "gs-kayit", "bos");
            var bant = U.Gecirgen(kart, "gs-kayit-bant");
            U.Kalin(bant, BuyukHarf(Dil.F("{0}. yuva", slot + 1)), "gs-kayit-yuva");
            var logo = U.Gecirgen(kart, "gs-kayit-logo", "bos");
            U.Kalin(logo, "+", "gs-kayit-harf");   // dil:yok
            U.Kalin(kart, Dil.L("Boş yuva"), "gs-kayit-ad");
            var bilgiler = U.Gecirgen(kart, "gs-kayit-bilgiler");
            bool tecrubeVar = GsTecrube(bilgiler, slot);   // u98: kaydı gitse de yuvanın tecrübesi kalır; istenirse sıfırlanır
            U.Gecirgen(kart, "gs-esnek");
            var alt = U.Gecirgen(kart, "gs-kayit-alt");
            if (confirmDeleteSlot == slot)
            {
                // u98: kaydı olmayan ama tecrübesi kalan yuva: tecrübeyi de sil
                U.Yazi(alt, Dil.L("Bu yuvanın tecrübesi ve rozetleri silinsin mi?"), "gs-soru");
                var onay = U.Gecirgen(alt, "gs-kayit-onay");
                GsDugme(onay, Dil.L("Evet, sıfırla"), () =>
                {
                    if (!MasaTikSerbest()) return;
                    deferred = () => { Tecrube.YuvayiSifirla(slot); confirmDeleteSlot = -1; kurKayitImza = null; };
                }, "gs-kucuk", "gs-tehlike", "dolu");
                GsDugme(onay, Dil.L("Vazgeç"), () => confirmDeleteSlot = -1, "gs-kucuk");
                return;
            }
            // u97: boş yuvada yeni şirket kur (yeni oyun bu yuvaya kaydedilir)
            GsDugme(alt, Dil.L("+ Yeni şirket kur"), () =>
            {
                if (!MasaTikSerbest()) return;
                newGameSlot = slot;
                AnaEkranaGec(AnaEkran.Kurulum);
            }, "gs-yeni");
            if (tecrubeVar) GsDugme(alt, Dil.L("Sıfırla"), () => { if (MasaTikSerbest()) confirmDeleteSlot = slot; }, "gs-kucuk", "gs-tehlike");
        }

        /// <summary>KurulumKaldir'dan: oyun başlayınca ya da ana menüye dönülünce. Bir dahaki sefere ana menüden başlar.</summary>
        void AnaMenuKaldir()
        {
            anaEkran = AnaEkran.Menu;
            amMenu = null;
            amKayit = null;
            amAyar = null;
            amDevam = null;
            amTecrube = null;
            amOdul = null;
            amHata = null;
            amKayitHata = null;
            kurKayitKap = null;
            ay = null;
            amArka = amLogoKap = amLogoResim = amLogoParilti = amIpucu = amSon = amSonSerit = null;
            amIpucuYazi = amIpucuNo = amSonAd = amSonAlt = null;
            amSonImza = null;
            amIpucuUst = amSonDar = false;
            amDevamSerit = amIpucuSure = null;
            amAyarKaydir = null;
            amSekmeler.Clear();
            amCam = false;
            gsArkalar.Clear(); gsKarartlar.Clear(); gsKokler.Clear();
            am3B = false;
            KysSifirla();   // KANCA: kayıtlar sahnesi (UiKayitlarSahne.cs)
            AgSifirla();    // garaj ana menüsünün düzeni (UiAnaMenuSutun.cs)
            AmgSifirla();   // amGaraj = false
        }

        void AnaEkranaGec(AnaEkran ekran)
        {
            anaEkran = ekran;
            confirmDeleteSlot = -1;
            confirmOldSlot = -1;
            kurNasilAcik = false;
        }

        /// <summary>Esc: alt ekranda bir geri (şirket kurulumu → kayıtlar → ana menü). Ana menüde bir şey yapmaz.</summary>
        bool AnaMenuEscGeri()
        {
            if (kurulumKok == null) return false;
            if (kurNasilAcik) { kurNasilAcik = false; return true; }
            if (testBolumuAcik) { testBolumuAcik = false; return true; }
            switch (anaEkran)
            {
                case AnaEkran.Kurulum: AnaEkranaGec(AnaEkran.Kayitlar); return true;
                case AnaEkran.Kayitlar:
                case AnaEkran.Ayarlar: AnaEkranaGec(AnaEkran.Menu); return true;
                default: return false;
            }
        }

        // ------------------------------------------------------------------ her kare (KurulumYaz'ın sonunda)

        /// <summary>
        /// u199: hareketli 3D arka plan (AnaMenuKosu). Her kare: sahne istenir (şirket kurulumu, rozet panosu ve ödül duvarı opak:
        /// o sırada kamera durur); hazır ve görünürse kökler saydamlaşır, statik görseller söner (AnaMenu.uss: am-3b / gs-3b).
        /// </summary>
        void Am3BUygula(int sonYuva)
        {
            bool b3 = false;
            if (amGaraj)
            {
                // garaj arka planı: 3D sokak sahnesi kurulmaz (açıksa kapanır); bisiklet ve çanta son oyunun renginde
                AnaMenuKosu.Kapat();
                AmgRenkYaz(sonYuva);
            }
            else if (amCam)
            {
                var sd = sonYuva >= 0 ? slotSaves[sonYuva] : null;
                if (sd != null && sd.primary.a > 0.01f) AnaMenuKosu.Renkler(sd.primary, sd.secondary);
                else AnaMenuKosu.Renkler(new Color(0.94f, 0.48f, 0.10f), new Color(1f, 0.95f, 0.85f));
                b3 = AnaMenuKosu.Surdur(anaEkran != AnaEkran.Kurulum && !panoAcik && !odulDuvariAcik);
            }
            if (b3 == am3B) return;
            am3B = b3;
            amMenu.EnableInClassList("am-3b", b3);
            amArka?.EnableInClassList("sonuk", b3);
            foreach (var k in gsKokler) k.EnableInClassList("gs-3b", b3);
            foreach (var a in gsArkalar) a.EnableInClassList("sonuk", b3);
            foreach (var k in gsKarartlar) k.EnableInClassList("b3", b3);
        }

        void AnaMenuYaz()
        {
            if (amMenu == null) return;
            Am3BUygula(EnYeniYuva());
            U.Goster(amMenu, anaEkran == AnaEkran.Menu);
            U.Goster(amKayit, anaEkran == AnaEkran.Kayitlar);
            U.Goster(amAyar, anaEkran == AnaEkran.Ayarlar);
            U.Goster(kurulumKok, anaEkran == AnaEkran.Kurulum);

            // Yükleme hatası: ana menüde ve kayıtlar ekranında da görünsün (yükleme artık buradan yapılıyor)
            bool hata = !string.IsNullOrEmpty(GameBootstrap.LastLoadError);
            U.Goster(amHata, hata);
            U.Goster(amKayitHata, hata);
            if (hata)
            {
                U.Metin(amHata, GameBootstrap.LastLoadError);
                U.Metin(amKayitHata, GameBootstrap.LastLoadError);
            }

            if (anaEkran == AnaEkran.Menu)
            {
                int slot = EnYeniYuva();
                U.Goster(agDevamKap ?? amDevam.d, slot >= 0);   // garajda düğme, arkasındaki ışıkla birlikte
                if (slot >= 0)
                {
                    var sd = slotSaves[slot];
                    string ad = string.IsNullOrEmpty(sd.companyName) ? "?" : sd.companyName;
                    U.Metin(amDevam.alt, Dil.F("{0} · {1}. gün · {2}. yuva", ad, sd.companyDay, slot + 1) + (SaveSystem.IsOld(sd) ? Dil.L(" · eski sürüm") : ""));
                    if (amDevamSerit != null)   // u196: "Devam et"in kenarındaki şerit son oyunun şirket renginde
                    {
                        Color serit = sd.primary.a > 0.01f ? U.A(sd.primary, 1f) : new Color(1f, 0.77f, 0.25f);
                        if (serit != amDevamSeritRenk) { amDevamSeritRenk = serit; U.Zemin(amDevamSerit, serit); }
                    }
                }
                // u98: tecrübe yuvaya bağlı; ana menüdeki düğme en son oynanan yuvanınkini açar (her yuvanınki Kayıtlar'da)
                int ty = slot >= 0 ? slot : SaveSystem.Slot;
                if (!panoAcik && !odulDuvariAcik) Tecrube.YuvayaGec(ty);
                if (amGaraj) AgMenuYaz(slot);   // şirket rozeti, tecrübe ayrıntısı, ödül duvarı rozeti (UiAnaMenuSutun.cs)
                else
                {
                    long puan = Tecrube.Veri.puan;
                    U.Metin(amTecrube, puan > 0 ? Dil.F("Tecrübe ({0} puan · {1}. yuva)", puan, Tecrube.Yuva + 1) : Dil.F("Tecrübe ({0}. yuva)", Tecrube.Yuva + 1));
                    if (amOdul != null) U.Metin(amOdul, OdulDuvariDugmeYazisi());
                }
                SonOyunYaz(slot);
            }
            else if (anaEkran == AnaEkran.Ayarlar && ay != null)
            {
                ay.Basla();
                if (amCam)
                {
                    // u196: yalnız seçili bölüm; soldaki listede seçili olan işaretli
                    for (int i = 0; i < amSekmeler.Count; i++) amSekmeler[i].EnableInClassList("secili", i == amAyarBolum);
                    AyarBolumu(ay, amAyarBolum);
                }
                else AyarlarIcerik(ay);
                ay.Bitir();
            }
        }

        // ------------------------------------------------------------------ u192: giriş ekranı (görseller, canlandırma, ipucu, son oyun)

        /// <summary>Sağ alttaki "Son oyun" kartı: en yeni kaydın şirketi, günü, tarihi ve kasası (şirket renginde şerit). Kayıt yoksa gizli.</summary>
        void SonOyunYaz(int slot)
        {
            if (amSon == null) return;
            var sd = slot >= 0 ? slotSaves[slot] : null;
            string imza = sd == null ? "" : slot + "|" + sd.savedAt + "|" + sd.companyDay + "|" + (int)Dil.Aktif;
            U.Goster(amSon, sd != null && !amSonDar);
            if (imza == amSonImza || sd == null) return;
            amSonImza = imza;
            U.Metin(amSonAd, string.IsNullOrEmpty(sd.companyName) ? "?" : sd.companyName);
            if (amSonAlt != null)
                U.Metin(amSonAlt, Dil.F("{0}. gün ({1}) · kasa {2}", sd.companyDay, KayitTarihi(sd), (sd.economy != null ? Ft(sd.economy.money) : "?")));
            else AgSonYaz(sd);   // garajda gün ve kasa ayrı satırlarda
            U.Zemin(amSonSerit, sd.primary.a > 0.01f ? sd.primary : new Color(1f, 0.77f, 0.25f));
        }

        /// <summary>"2026-12-10 u191 (açıklama)" → "2026-12-10 u191".</summary>
        static string KisaSurum(string surum)
        {
            if (string.IsNullOrEmpty(surum)) return "";
            int p = surum.IndexOf(" (", System.StringComparison.Ordinal);
            return p > 0 ? surum.Substring(0, p) : surum;
        }

        /// <summary>İpucu kartının içi (başlık, numara, yazı, süre çizgisi) ve olayları; amIpucu kurulmuş olmalı (iki düzende ortak).</summary>
        void AmIpucuIcerikKur()
        {
            var ipBas = U.Gecirgen(amIpucu, "am-ipucu-bas");
            U.Gecirgen(ipBas, "am-ipucu-nokta");
            U.Kalin(ipBas, BuyukHarf(Dil.L("İpucu")), "am-ipucu-etiket");
            amIpucuNo = U.Yazi(ipBas, "", "am-ipucu-no");
            amIpucuYazi = U.Yazi(amIpucu, "", "am-ipucu-yazi");
            amIpucuSure = U.Gecirgen(amIpucu, "am-ipucu-sure");   // u196: sıradaki ipucuna kalan süre (AnaMenuCanlandir)
            amIpucuUst = false;
            amIpucu.RegisterCallback<PointerEnterEvent>(_ => amIpucuUst = true);
            amIpucu.RegisterCallback<PointerLeaveEvent>(_ => amIpucuUst = false);
            amIpucu.RegisterCallback<ClickEvent>(e => { e.StopPropagation(); AmIpucuGec(); });
            amIpucuSira = Random.Range(0, AmIpuclari.Length);
            AmIpucuYaz();
        }

        void AmIpucuYaz()
        {
            var ip = AmIpuclari;
            if (amIpucuYazi == null || ip.Length == 0) return;
            amIpucuSira = ((amIpucuSira % ip.Length) + ip.Length) % ip.Length;
            U.Metin(amIpucuYazi, ip[amIpucuSira]);
            U.Metin(amIpucuNo, (amIpucuSira + 1) + " / " + ip.Length);   // dil:yok
            amIpucuZaman = Time.realtimeSinceStartup;
        }

        /// <summary>Sıradaki ipucu: yazı söner (AnaMenu.uss geçişi), değişir, yeniden belirir.</summary>
        void AmIpucuGec()
        {
            if (amIpucuYazi == null) return;
            amIpucuZaman = Time.realtimeSinceStartup;
            var yazi = amIpucuYazi;
            yazi.AddToClassList("gizli");
            amIpucuNo?.AddToClassList("gizli");
            yazi.schedule.Execute(() =>
            {
                if (amIpucuYazi != yazi) return;   // menü bu arada kaldırıldı
                amIpucuSira++;
                AmIpucuYaz();
                yazi.RemoveFromClassList("gizli");
                amIpucuNo?.RemoveFromClassList("gizli");
            }).StartingIn(230);
        }

        /// <summary>Ekran boyu değişince: logo yüksekliği kalan yere göre (düğmeler ve ipucu sığsın), dar ekranda son oyun kartı gizli.</summary>
        void AmBoyutla()
        {
            if (amMenu == null) return;
            float h = amMenu.layout.height, w = amMenu.layout.width;
            if (float.IsNaN(h) || float.IsNaN(w) || h <= 0f || w <= 0f) return;
            AmgOlcekle();   // garaj sahnesi "cover" (yalnız garajda)
            if (amLogoKap != null)
            {
                var doku = AnaMenuGorselleri.Logo;
                float oran = doku != null && doku.height > 0 ? (float)doku.width / doku.height : 2.2f;
                float lh = amGaraj ? Mathf.Clamp(h - AgBoyutla(w), 96f, 240f) : Mathf.Clamp(h - 580f, 96f, 250f);
                float lw = Mathf.Min(lh * oran, w * 0.9f);
                lh = lw / oran;
                if (Mathf.Abs(amLogoKap.resolvedStyle.height - lh) > 1f || Mathf.Abs(amLogoKap.resolvedStyle.width - lw) > 1f)
                {
                    amLogoKap.style.width = lw;
                    amLogoKap.style.height = lh;
                }
            }
            else if (amGaraj) AgBoyutla(w);
            amSonDar = w < 1080f;   // ortadaki panelle çakışmasın (görünürlük SonOyunYaz'da)
        }

        /// <summary>Her ~33 ms (yalnız ana menüdeyken): arka planda çok yavaş yakınlaşma, logoda nefes ve parıltı, ipucu döngüsü.</summary>
        void AnaMenuCanlandir()
        {
            if (amMenu == null || anaEkran != AnaEkran.Menu) return;
            float t = Time.realtimeSinceStartup;
            if (amGaraj) { AmgCanlandir(t); AgCanlandir(t); }   // UiAnaMenuGaraj.cs, UiAnaMenuSutun.cs
            if (amArka != null)
            {
                float z = 1.012f + 0.038f * (0.5f - 0.5f * Mathf.Cos(t * (2f * Mathf.PI / 50f)));
                amArka.style.scale = new Scale(new Vector3(z, z, 1f));
            }
            if (amLogoResim != null)
            {
                float n = 1f + 0.014f * Mathf.Sin(t * (2f * Mathf.PI / 4.8f));
                amLogoResim.style.scale = new Scale(new Vector3(n, n, 1f));
            }
            if (amLogoParilti != null)
                amLogoParilti.style.opacity = 0.40f + 0.22f * Mathf.Sin(t * (2f * Mathf.PI / 4.8f) - 0.7f);
            if (amIpucuSure != null)   // u196: sıradaki ipucuna kalan süre (fare karttayken döngü durur, çizgi de)
                amIpucuSure.style.width = Length.Percent(amIpucuUst ? 0f : Mathf.Clamp01((t - amIpucuZaman) / AmIpucuSn) * 100f);
            if (amIpucuYazi != null && !amIpucuUst && t - amIpucuZaman >= AmIpucuSn) AmIpucuGec();
        }

        /// <summary>En son kaydedilen yuva (kayıt yoksa −1). Kayıt zamanı "yyyy-MM-dd HH:mm": sıralı karşılaştırma yeter.</summary>
        int EnYeniYuva()
        {
            int enYeni = -1;
            for (int i = 0; i < SaveSystem.SlotCount; i++)
            {
                if (slotSaves[i] == null) continue;
                if (enYeni < 0 || string.CompareOrdinal(slotSaves[i].savedAt ?? "", slotSaves[enYeni].savedAt ?? "") > 0) enYeni = i;
            }
            return enYeni;
        }

        /// <summary>"Devam et": en yeni kaydı yükler. Eski sürümden bir kayıtsa kayıtlar ekranına gider (uyarı ve "Yine de aç" orada).</summary>
        void AnaMenuDevam()
        {
            if (!MasaTikSerbest()) return;
            int slot = EnYeniYuva();
            if (slot < 0) return;
            if (SaveSystem.IsOld(slotSaves[slot]))
            {
                AnaEkranaGec(AnaEkran.Kayitlar);
                return;
            }
            deferred = () => YuklemePerdesi.Baslat(() =>   // u143: yükleme ekranı
            {
                SaveSystem.Slot = slot;
                if (!GameBootstrap.I.LoadGame()) setupSaveChecked = false;
            }, PerdeSirketi(slotSaves[slot]));
        }

        static void OyundanCik()
        {
#if UNITY_EDITOR
            UnityEditor.EditorApplication.isPlaying = false;
#else
            Application.Quit();
#endif
        }

        // ------------------------------------------------------------------ ayarlar ekranı

        static string[] _SehirTuruAdlari_d; static int _SehirTuruAdlari_s;   // u165: dil metni: oyun başında kurulur (Dil.Kur)
        static string[] SehirTuruAdlari => Dil.Kur(ref _SehirTuruAdlari_d, ref _SehirTuruAdlari_s, () => new string[] { Dil.L("Organik"), Dil.L("Izgara (eski)") });

        /// <summary>Düz görünümde (görsel yokken) bütün bölümler alt alta; cam temada yalnız seçili bölüm (AnaMenuYaz → AyarBolumu).</summary>
        void AyarlarIcerik(Yazici y)
        {
            for (int i = 0; i < AmAyarBolumSayisi; i++) AyarBolumu(y, i);
        }

        /// <summary>Ayarlar ekranının bir bölümü: 0 Dil, 1 Şehir, 2 Ses, 3 Ekran, 4 Grafik, 5 Klavye (cam temadaki sol listenin sırası).</summary>
        void AyarBolumu(Yazici y, int bolum)
        {
            switch (bolum)
            {
                case 0:
                    DilAyari(y);   // u165
                    break;
                case 1:
                    // u146: şehir türü (organik varsayılan). Kayıtlar türe göre ayrı tutulur: liste yenilenir.
                    y.Bolum(Dil.L("Şehir"), Dil.L("Organik: gerçek harita planından eğri sokaklı, nehirli şehir (varsayılan). Izgara: eski dama tahtası şehir. ") +
                                     Dil.L("Kayıtlar şehir türüne göre ayrıdır; değiştirince o türün kayıtları görünür."));
                    y.Secim(SehirTuruAdlari, SehirPlani.Aktif ? 0 : 1, v =>
                    {
                        SehirPlani.Ayarla(v == 0);
                        setupSaveChecked = false;
                        kurKayitImza = null;
                    });
                    break;
                case 2:
                    y.Bolum(Dil.L("Ses"));
                    SesAyarlari(y, false);
                    break;
                case 3:
                    y.Bolum(Dil.L("Ekran"));
                    y.Kucuk(Dil.L("Ekran modu"));
                    y.Secim(EkranModuAdlari, EkranModuIndeksi(), v => Screen.fullScreenMode = EkranModlari[v]);
                    if (amCozunurlukler.Count == 0) CozunurlukleriTopla();
                    y.Kucuk(Dil.F("Çözünürlük (şu an {0} × {1})", Screen.width, Screen.height));
                    y.Secim(amCozunurlukAdlari, CozunurlukIndeksi(), v =>
                    {
                        var r = amCozunurlukler[v];
                        Screen.SetResolution(r.x, r.y, Screen.fullScreenMode);
                    }, true);
                    if (Application.isEditor)
                        y.Kucuk(Dil.L("Unity Editor'de ekran modu ve çözünürlük değişmez; oyunun derlenmiş sürümünde uygulanır."));
                    y.Kucuk(Dil.L("Arayüz görünümü (v2 Neşeli: açık paneller, 3B simgeler · Klasik: koyu)"));
                    y.Secim(HudV2Adlar, HudV2 ? 0 : 1, v => HudV2 = v == 0);
                    y.Kucuk(Dil.L("Arayüz boyutu"));
                    y.Secim(UiSizeNames, UiSizeSetting, v => UiSizeSetting = v);
                    break;
                case 4:
                    y.Bolum(Dil.L("Grafik"), Dil.L("Oyun kasıyorsa kaliteyi düşür. Otomatik: oyun kare hızına bakıp kendisi ayarlar."));
                    y.Secim(amKaliteAdlari, GrafikKalitesi.Ayar == GrafikKalitesi.Otomatik ? 0 : GrafikKalitesi.Ayar + 1,
                            v => GrafikKalitesi.Ayar = v == 0 ? GrafikKalitesi.Otomatik : v - 1);
                    y.Kucuk(Dil.F("Kare sınırı: saniyede en çok kaç kare çizilsin. Ekranın {0} Hz; fazlası ekranda görünmez.", GrafikKalitesi.EkranHz));
                    y.Secim(amKareAdlari, AmKareIndeksi(GrafikKalitesi.KareSiniriSecimi), v => GrafikKalitesi.KareSiniriSecimi = AmKareSecimi(v));
                    OlcekAyari(y);      // çözünürlük ölçeği (UiAyarlarGorunum.cs)
                    // u199: ana menünün hareketli 3D arka planı (AnaMenuKosu); kapalıyken ya da Düşük kalitede statik görsel.
                    // Garaj arka planı kullanılırken 3D sahne hiç kurulmaz: ayar gizli (değeri korunur)
                    if (!amGaraj)
                    {
                        y.Onay(Dil.L("Ana menüde hareketli 3D sahne"), AnaMenuKosu.Etkin, v => AnaMenuKosu.Etkin = v);
                        y.Kucuk(Dil.L("Kapalıyken ya da grafik kalitesi Düşük'ken ana menüde sabit görsel gösterilir."));
                    }
                    GorunumAyari(y);   // çizim tarzı (klasik / çizgi film) ve fırça efekti (UiAyarlarGorunum.cs)
                    break;
                case AmKlavyeBolumu:
                    KlavyeAyari(y);   // kısayollar ve tuş atama (UiAyarlarKlavye.cs; tablo Core/Tuslar.cs)
                    break;
            }
        }

        static int EkranModuIndeksi()
        {
            var m = Screen.fullScreenMode;
            if (m == FullScreenMode.ExclusiveFullScreen) return 0;
            if (m == FullScreenMode.Windowed) return 2;
            return 1;   // pencereli tam ekran (Mac'te MaximizedWindow da buraya düşer)
        }

        /// <summary>Ekranın desteklediği çözünürlükler (yenileme hızı farkı atılır, küçükten büyüğe); şu anki de listede olur.</summary>
        void CozunurlukleriTopla()
        {
            amCozunurlukler.Clear();
            amCozunurlukAdlari.Clear();
            var gorulen = new HashSet<Vector2Int>();
            foreach (var r in Screen.resolutions)
            {
                var c = new Vector2Int(r.width, r.height);
                if (c.x < 1024 || c.y < 600 || !gorulen.Add(c)) continue;
                amCozunurlukler.Add(c);
            }
            var simdiki = new Vector2Int(Screen.width, Screen.height);
            if (gorulen.Add(simdiki)) amCozunurlukler.Add(simdiki);
            amCozunurlukler.Sort((a, b) => a.x != b.x ? a.x.CompareTo(b.x) : a.y.CompareTo(b.y));
            foreach (var c in amCozunurlukler) amCozunurlukAdlari.Add($"{c.x} × {c.y}");
        }

        int CozunurlukIndeksi()
        {
            var simdiki = new Vector2Int(Screen.width, Screen.height);
            int i = amCozunurlukler.IndexOf(simdiki);
            if (i >= 0) return i;
            amCozunurlukler.Clear();   // pencere elle boyutlandı: listeyi yeniden topla (şu anki boyut eklenir)
            CozunurlukleriTopla();
            return Mathf.Max(0, amCozunurlukler.IndexOf(simdiki));
        }

        // Kare sınırı şeridi: 30, 60, ekranın yenileme hızı, sınırsız (UiAyarlar'dakiyle aynı sıra)
        static int AmKareIndeksi(int secim) => secim == 30 ? 0 : secim == 60 ? 1 : secim == GrafikKalitesi.KareSinirsiz ? 3 : 2;
        static int AmKareSecimi(int indeks) => indeks == 0 ? 30 : indeks == 1 ? 60 : indeks == 3 ? GrafikKalitesi.KareSinirsiz : GrafikKalitesi.KareEkran;
    }

    /// <summary>
    /// u192: "Order Please" giriş ekranının görselleri: Resources/UI/AnaMenu/arka.png (2048×1152 sokak sahnesi), logo.png (saydam
    /// 3D logo) ve u196'dan beri arka_bulanik.png (1024×576: sahnenin bulanık, karartılmış hâli; Kayıtlı oyunlar ve Ayarlar'ın arka
    /// planı). Unity'de Kurye Tycoon > Blender > Ana menü görsellerini üret (Tools/Blender/ana_menu.py). Dosya yoksa null döner;
    /// ana menü (UiAnaMenu) ve yükleme ekranı (YuklemePerdesi) o zaman eski düz görünümü çizer; yalnız arka_bulanik.png yoksa alt
    /// ekranlar keskin sahneyi daha koyu perdeyle gösterir. Stil: Resources/UI/Arayuz/AnaMenu.uss.
    /// </summary>
    public static class AnaMenuGorselleri
    {
        static bool arandi;
        static Texture2D arka, arkaBulanik, logo, logoTema, parilti, altinGecis, toonLogo;
        static int logoSurum;
        static StyleSheet stil, toonStil;
        static bool toonArandi;
        static Font toonYazi, toonYaziKalin;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void OyunBasi() { arandi = false; arka = null; arkaBulanik = null; logo = null; logoTema = null; parilti = null; altinGecis = null; stil = null; toonArandi = false; toonLogo = null; toonStil = null; toonYazi = toonYaziKalin = null; }

        static void Ara()
        {
            if (arandi) return;
            arandi = true;
            arka = Resources.Load<Texture2D>("UI/AnaMenu/arka");
            arkaBulanik = Resources.Load<Texture2D>("UI/AnaMenu/arka_bulanik");
            logo = Resources.Load<Texture2D>("UI/AnaMenu/logo");
            logoTema = Resources.Load<Texture2D>("UI/AnaMenu/logo_tema");
            stil = Resources.Load<StyleSheet>("UI/Arayuz/AnaMenu");
            if (stil == null) Debug.LogWarning("Kurye Tycoon · ana menü stili bulunamadı: Resources/UI/Arayuz/AnaMenu.uss");
        }

        public static Texture2D Arka { get { Ara(); return arka; } }
        /// <summary>Yükleme ekranının arka planı: garaj arka planı kullanılıyorsa garaj (UiAnaMenuGaraj.cs), yoksa sokak (arka.png). Yoksa null.</summary>
        public static Texture2D PerdeArka => AnaMenuGaraj.Aktif ? AnaMenuGaraj.Sahne : Arka;
        /// <summary>u196: sahnenin bulanık, karartılmış hâli (alt ekranların arka planı). Yoksa null.</summary>
        public static Texture2D ArkaBulanik { get { Ara(); return arkaBulanik; } }
        /// <summary>u247: "eski logo" ayarı (PlayerPrefs; kayıt değil). 1: temalı logo üretilmiş olsa da eski logo.png gösterilir (toon
        /// garajda da: toon logosu temalı tasarımın toon hâlidir). Editörde Kurye Tycoon > Deneme: Fırça efekti > Logo: yeni / eski.</summary>
        public const string LogoEskiAnahtar = "KuryeTycoon.LogoEski";
        public static bool LogoEski
        {
            get => PlayerPrefs.GetInt(LogoEskiAnahtar, 0) == 1;
            set
            {
                if (value == LogoEski) return;
                PlayerPrefs.SetInt(LogoEskiAnahtar, value ? 1 : 0);
                PlayerPrefs.Save();
                logoSurum++;
            }
        }
        /// <summary>Logo seçimi her değiştiğinde artar (açık ana menü bir sonraki karede baştan kurulur: GameUI.KurulumGuncelle).</summary>
        public static int LogoSurum => logoSurum;
        /// <summary>Temalı logo üretilmiş (Resources/UI/AnaMenu/logo_tema.png; Kurye Tycoon > Blender > Logoyu üret (temalı harfler)).</summary>
        public static bool LogoTemaVar { get { Ara(); return logoTema != null; } }
        /// <summary>Logo. Eski logo seçiliyse (LogoEski) hep logo.png. Değilse: toon garajda düz renkli toon logosu
        /// (Resources/UI/AnaMenuToon/logo.png; temalı tasarımın toon hâli), yoksa / orijinal stilde temalı logo (logo_tema.png),
        /// o da yoksa logo.png.</summary>
        public static Texture2D Logo
        {
            get
            {
                Ara();
                if (LogoEski) return logo;
                if (AnaMenuGaraj.ToonEtkin) { ToonAra(); if (toonLogo != null) return toonLogo; }
                return logoTema != null ? logoTema : logo;
            }
        }
        /// <summary>Toon ana menü stili (AnaMenuToon.uss; "am-toon" sınıfıyla) ve el yazısı (Comic Relief; yalnız Latin / Kiril dillerde).</summary>
        public static StyleSheet ToonStil { get { ToonAra(); return toonStil; } }
        public static Font ToonYazi { get { ToonAra(); return UITheme.DilYaziTipi(Dil.Aktif) != null ? null : toonYazi; } }
        public static Font ToonYaziKalin { get { ToonAra(); return UITheme.DilYaziTipi(Dil.Aktif) != null ? null : (toonYaziKalin != null ? toonYaziKalin : toonYazi); } }

        static void ToonAra()
        {
            if (toonArandi) return;
            toonArandi = true;
            toonLogo = Resources.Load<Texture2D>("UI/AnaMenuToon/logo");
            toonStil = Resources.Load<StyleSheet>("UI/Arayuz/AnaMenuToon");
            toonYazi = Resources.Load<Font>("Fonts/ComicRelief-Regular");
            toonYaziKalin = Resources.Load<Font>("Fonts/ComicRelief-Bold");
        }
        public static StyleSheet Stil { get { Ara(); return stil; } }

        /// <summary>Logonun arkasındaki yumuşak sıcak parıltı (kodda üretilen yuvarlak geçiş; dosya gerekmez).</summary>
        public static Texture2D Parilti
        {
            get
            {
                if (parilti != null) return parilti;
                const int n = 128;
                parilti = new Texture2D(n, n, TextureFormat.RGBA32, false)
                {
                    name = "AnaMenu_parilti",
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
                        a = a * a * (3f - 2f * a) * a;   // kenara doğru yumuşak sönüm
                        px[y * n + x] = new Color32(255, 206, 128, (byte)Mathf.RoundToInt(a * 255f));
                    }
                parilti.SetPixels32(px);
                parilti.Apply(false, true);
                return parilti;
            }
        }

        /// <summary>
        /// u196: ana düğmelerin ("Devam et", "Yükle") altın-turuncu dikey geçişi (UI Toolkit'te USS geçişi yok; kodda üretilen
        /// 4×64 doku, düğmeye gerilir). Üstte açık altın, altta sıcak turuncu; en üstte ince bir ışık çizgisi.
        /// </summary>
        public static Texture2D AltinGecis
        {
            get
            {
                if (altinGecis != null) return altinGecis;
                const int w = 4, h = 64;
                altinGecis = new Texture2D(w, h, TextureFormat.RGBA32, false)
                {
                    name = "AnaMenu_altin_gecis",
                    wrapMode = TextureWrapMode.Clamp,
                    filterMode = FilterMode.Bilinear,
                    hideFlags = HideFlags.DontSave,
                };
                var ust = new Color(1.00f, 0.84f, 0.45f);
                var orta = new Color(0.99f, 0.69f, 0.28f);
                var alt = new Color(0.92f, 0.50f, 0.17f);
                var px = new Color32[w * h];
                for (int y = 0; y < h; y++)
                {
                    float t = y / (float)(h - 1);   // 0 alt, 1 üst
                    Color c = t < 0.5f ? Color.Lerp(alt, orta, t * 2f) : Color.Lerp(orta, ust, (t - 0.5f) * 2f);
                    if (y >= h - 3) c = Color.Lerp(c, Color.white, 0.35f);
                    Color32 c32 = c;
                    for (int x = 0; x < w; x++) px[y * w + x] = c32;
                }
                altinGecis.SetPixels32(px);
                altinGecis.Apply(false, true);
                return altinGecis;
            }
        }
    }
}
