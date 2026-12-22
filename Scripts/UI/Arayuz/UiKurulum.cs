using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Kurulum ekranı (oyun başlamadan; u90'da sade tasarım): tam ekran bir ana menü.
    ///  • Üstte başlık ve hikâye (2–3 satır), sağda "Geliştirici testi" (yalnız Editor ve geliştirme sürümü).
    ///  • Solda dar sütun: yükleme hatası, kayıtlı oyunlar (en yeni kayıt şirket renginde "Devam et"), tecrübe kutusu
    ///    (UiRozetPanosu.cs) ve "Nasıl oynanır?".
    ///  • Ortada iki kutu: "Şirketin" (önizleme, ad; "Renkler" sekmesinde ana, ikincil ve simge rengi, "Arma" sekmesinde simge
    ///    ve desen; "+" özel renk kaydırıcılarını açar; arma UiArma.cs ile çizilir) ve "Oyun"
    ///    (zorluk, oyun türü karoları, olay anlatıcısı; her birinin altında seçili olanın açıklaması).
    ///  • Altta sabit şerit: yeni oyunun kayıt yuvası (üstüne yazma uyarısı) ve "Şirketi Kur ve Başla".
    /// "Nasıl oynanır?" ve geliştirici testi ekranın üstünde açılan pencerelerdir; rozet panosu da (UiRozetPanosu.cs) burada açılır.
    /// Ekranın vurgu rengi seçilmekte olan şirket rengidir (primary / secondary), UITheme.Accent değil: renk seçildikçe değişir.
    /// Ağaç bir kez kurulur (KurulumKokKur), değerler her kare yerinde güncellenir (KurulumYaz): yazı alanı odağını, düğmeler
    /// üstüne gelme durumunu kaybetmez. Kayıt listesi yalnız imzası değişince yeniden kurulur; test penceresi Yazici ile yazılır.
    /// Ayrı bir UIDocument: oyunun asıl arayüzü (UiKok.UiKur) oyun başlayınca kurulur, bu ekran o zaman kaldırılır;
    /// Esc menüsünden ana menüye dönülünce yeniden kurulur. Görünüm Kurye.uss'te ("kurulum-" sınıfları, u90 bölümü).
    /// Yeni oyun ekranı, görselleri varsa 3D sahneyle kurulur (UiKurulumSahne.cs, Kurulum3D.uss): aynı form parçaları, başka yerleşim.
    /// </summary>
    public partial class GameUI
    {
        /// <summary>Seçenek şeridi ya da karo grubu: elemanlar bir kez kurulur, seçili olan değişince boyanır.</summary>
        class KurSecim
        {
            public VisualElement kok;
            public readonly List<Label> ogeler = new List<Label>();
            public bool karo;
            public int sonSecili = -2;
            public Color sonAna, sonIkincil;
        }

        /// <summary>Şirket renginde düğme (renk her kare seçili renge göre boyanır).</summary>
        class KurVurgu
        {
            public Button d;
            public Label yazi, alt;
            public bool ust;     // fare üstünde
            public bool kayit;   // kayıt listesinin düğmesi (liste yeniden kurulunca atılır)
        }

        UIDocument kurulumDoc;
        PanelSettings kurulumPanel;
        VisualElement kurulumKok;
        bool kurulumV2;   // kurulum ekranı hangi görünümle kuruldu
        int kurulumGarajSurum;   // ... ve garaj render'ının hangi stil sürümüyle (AnaMenuGaraj.Surum; değişince baştan kurulur)
        Yazici ky;                   // yalnız geliştirici testi penceresinin içeriği
        int setupSenaryo;            // oyun türü (Senaryo.Tur)
        bool iflasAyarYuklendi, iflasEkranAyarlandi;   // u133
        int setupAnlatici = 1;       // olay anlatıcısı (Anlatici.Tur), varsayılan Klasik

        readonly List<KurVurgu> kurVurgular = new List<KurVurgu>();
        readonly List<VisualElement> kurSeritler = new List<VisualElement>();
        // 0 ana, 1 ikincil, 2 armanın simge rengi ("Renkler" sekmesi); 3 armanın zemin rengi, 4 armanın desen rengi ("Arma" sekmesi;
        // ikisi de otomatik olabilir: başlıklarında "A" kutusu, paletleri tek sıra)
        const int RenkTuru = 5;
        const int RenkZemin = 3, RenkDesen = 4;
        const int SimgeSirasi = 7, DesenSirasi = 7;   // "Arma" sekmesinde sıra başına kutu (şekiller tek sırada: UiArma.SekilSayisi = 7)
        readonly VisualElement[] kurulumRenkler = new VisualElement[Presets.Length * RenkTuru];   // önce ana, sonra ikincil, sonra simge, zemin, desen renginin kutuları (zemin / desende yalnız ilk sıra kurulur: gerisi null)
        readonly VisualElement[] kurOzelRenk = new VisualElement[RenkTuru];
        readonly VisualElement[] kurOtoRenk = new VisualElement[RenkTuru];   // "Otomatik" (A) kutuları: yalnız zemin ve desen renginde, ötekiler null
        readonly Label[] kurOtoHarf = new Label[RenkTuru];
        // "Şirketin" kutusunun sekmeleri (0 Renkler, 1 Arma) ve arma seçenekleri: her kutunun içinde küçük bir arma (UiArma)
        int kurSirketSekme;
        KurSecim kurSekme;
        VisualElement kurSekmeRenkler, kurSekmeArma;
        readonly List<VisualElement> kurSimgeKutular = new List<VisualElement>(), kurDesenKutular = new List<VisualElement>();   // [0] = baş harf / düz
        readonly List<VisualElement> kurSekilKutular = new List<VisualElement>();   // [0] = yuvarlak köşeli kare
        Label kurSimgeBaslik, kurDesenBaslik, kurSekilBaslik;
        ScrollView kurSimgeKaydir;            // simge ızgarası kendi içinde kayar (48 simge: 7 sıra; 4,5 sıra görünür)
        int kurSimgeGorunen = int.MinValue;   // en son görünür yere kaydırılan seçim (armaSimge değişince yeniden)
        readonly Slider[] kurKanal = new Slider[3];
        readonly Label[] kurKanalDeger = new Label[3];
        VisualElement kurKayitKap, kurOzel, kurNasilPerde, kurTestPerde;
        Label kurHikaye, kurHata, kurOzelBaslik, kurZorlukYazi, kurTurYazi, kurAnlaticiYazi, kurYuvaUyari, kurBaslaAlt;
        KurSecim kurZorluk, kurTur, kurAnlatici, kurYuva;
        string kurKayitImza;
        bool kurOzelAcik, kurNasilAcik;
        VisualElement onizZemin, onizArma, onizKurye, onizKuryeIc;
        Label onizAd, onizAlt;
        Color onizKenar = new Color(-1f, 0f, 0f);

        static string[] _NasilMaddeleri_d; static int _NasilMaddeleri_s;   // u165: dil metni: oyun başında kurulur (Dil.Kur)
        static string[] NasilMaddeleri => Dil.Kur(ref _NasilMaddeleri_d, ref _NasilMaddeleri_s, () => new string[] {
            Dil.L("Dükkanlarla anlaş, kurye al, siparişleri zamanında teslim ettir. Hızlı teslimat puanını ve pazar payını büyütür."),
            Dil.L("Gelirin: dükkan komisyonu ve teslimat ücreti. Giderin: kurye hakedişi, ekipman, geliştirmeler, personel."),
            Dil.L("Kuryeler serbest çalışır: saatte iyi kazanırsa mutlu olur, uzun günler biriktikçe yorulur. Çok kurye alırsan iş başına düşen kazanç azalır."),
            Dil.L("İtibar son iki haftanın müşteri puanıdır; iptal edilen sipariş 1 yıldız sayılır."),
            Dil.L("Büyüdükçe hızlanırsın: büyük kilometre taşları geliri kalıcı artırır, Operasyon otomasyonu günlük işleri devralır ve oyun kapalıyken de kazandırır. ") +
            Dil.L("Şirket değerlenince satıp daha büyük bir şehirde marka puanlarıyla yeniden başlayabilirsin."),
            Dil.L("Şehir yaşıyor: gündüz ve gece, hava, trafik ve şehir olayları siparişleri ve kuryeleri etkiler."),
            Dil.L("İlk hedef: banka kredisini zamanında ödemek. Sonrası: şehrin en büyük kurye şirketi olmak."),
        });

        /// <summary>Update'ten: oyun başlamadıysa kurulum ekranını kurar ve yeniler, başladıysa kaldırır.</summary>
        void KurulumGuncelle()
        {
            bool goster = GameBootstrap.I != null && !GameBootstrap.I.Started;
            if (!goster) { KurulumKaldir(); return; }
            U.Acik = HudV2;   // u104: ana menü ve kurulum da görünüm ayarını izler (bu satır UiGuncelle'den önce çalışır)
            // Görünüm ana menünün ayarlarından değişti: ekran yeni paletle baştan kurulur (hangi ekranda olunduğu korunur)
            // u133: KurulumKaldir ana menüye ve kapalı panoya sıfırlar; burada yalnız görünüm yenilenir, ekran ve pano korunur.
            // Eskiden ayar ilk karelerde yüklenince ekran yeniden kuruluyor, iflastan sonraki "kurulum + pano" isteği kayboluyor ve
            // oyuncu ana menüye düşüyordu.
            // Garaj render'ının stili değişti (orijinal / toon; AnaMenuGaraj.Stil): aynı yolla baştan kurulur (dokular yeni klasörden)
            if (kurulumKok != null && (kurulumV2 != HudV2 || kurulumGarajSurum != AnaMenuGaraj.Surum + AnaMenuGorselleri.LogoSurum))
            {
                var ekran = anaEkran;
                bool pano = panoAcik;
                KurulumKaldir();
                anaEkran = ekran;
                panoAcik = pano;
                return;
            }
            if (kurulumDoc == null)
            {
                kurulumPanel = ScriptableObject.CreateInstance<PanelSettings>();
                kurulumPanel.name = "Kurye Kurulum";
                kurulumPanel.scaleMode = PanelScaleMode.ConstantPixelSize;
                kurulumPanel.scale = UiOlcek();
                kurulumPanel.sortingOrder = 200;
                kurulumPanel.clearColor = false;
                var tema = Resources.Load<ThemeStyleSheet>("UI/Arayuz/Tema");
                if (tema != null) kurulumPanel.themeStyleSheet = tema;
                var go = new GameObject("Kurulum Ekranı (UI Toolkit)");
                go.SetActive(false);
                go.transform.SetParent(transform, false);
                kurulumDoc = go.AddComponent<UIDocument>();
                kurulumDoc.panelSettings = kurulumPanel;
                go.SetActive(true);
            }
            // u133: iflastan sonra yeni şirket batanın ayarlarıyla hazır (ad, renkler, zorluk, tür, anlatıcı, yuva). Kök kurulmadan önce:
            // ad kutusu değerini kurulurken alır.
            if (IflasAkisi.AyarVar && !iflasAyarYuklendi)
            {
                iflasAyarYuklendi = true;
                companyName = IflasAkisi.Ad;
                primary = IflasAkisi.Ana;
                secondary = IflasAkisi.Ikinci;
                armaSimge = IflasAkisi.ArmaSimge;
                armaDesen = IflasAkisi.ArmaDesen;
                armaSekil = IflasAkisi.ArmaSekil;
                armaRenk = IflasAkisi.ArmaRenk.a > 0.01f ? IflasAkisi.ArmaRenk : IflasAkisi.Ikinci;
                armaZeminRenk = IflasAkisi.ArmaZeminRenk;   // alfa 0 = otomatik
                armaDesenRenk = IflasAkisi.ArmaDesenRenk;
                setupDifficulty = (DifficultyLevel)IflasAkisi.Zorluk;
                setupDifficultyLoaded = true;
                setupSenaryo = IflasAkisi.Senaryo_;
                setupAnlatici = IflasAkisi.Anlatici_;
                if (IflasAkisi.Yuva >= 0) newGameSlot = IflasAkisi.Yuva;
            }
            if (kurulumKok == null && !KurulumKokKur()) return;   // panel bir sonraki karede hazır olur
            // Seçilmekte olan şirket CompanyProfile'da da güncel dursun (3D sahne, marka dokuları oradan okur). İflas akışının
            // "Hemen başla"sından önce: aşağıdaki KurulumBasla aynı değerleri yazar.
            KurulumProfilEsitle();
            // u133: iflas akışı (IflasAkisi.AyarVar) her arayüz örneğinde bir kez kurulum ekranını açar; tek seferlik PanoyuAc'a
            // güvenilmez. "Yeni şirkete geç" eski arayüzün karesinde çalışır: eski arayüz aynı karede kurulumu kurup bayrağı tüketiyor,
            // sonra yok ediliyordu; yeni arayüz bayrağı görmüyor ve ana menüden başlıyordu (oyuncunun "iflasta ana menüye atıyor" şikâyeti).
            if (IflasAkisi.AyarVar && !iflasEkranAyarlandi)
            {
                iflasEkranAyarlandi = true;
                Tecrube.PanoyuAc = false;
                anaEkran = AnaEkran.Kurulum;
                newGameSlot = IflasAkisi.Yuva >= 0 ? IflasAkisi.Yuva : SaveSystem.Slot;
                if (Tecrube.Veri.puan > 0 && IflasAkisi.Senaryo_ == (int)Senaryo.Tur.Klasik) { panoAcik = true; panoSifirlaOnay = false; }
                // u154: 2. sayfada "Hemen başla" seçildi (puan yok, pano yok): aynı ad, renk ve ayarlarla doğrudan kur
                if (IflasAkisi.HemenBasla && !panoAcik) { IflasAkisi.HemenBasla = false; KurulumBasla(); }
            }
            else if (Tecrube.PanoyuAc)
            {
                anaEkran = AnaEkran.Kurulum;    // u97: iflastan sonra ana menüyü atla, pano kurulumun üstünde açılır
                newGameSlot = SaveSystem.Slot;  // u98: yeni şirket batanın yuvasında kurulur (tecrübesi orada)
            }
            float s = UiOlcek();
            if (Mathf.Abs(kurulumPanel.scale - s) > 0.0005f) kurulumPanel.scale = s;
            KurulumYaz();
            PanoYenile();   // u88: rozet panosu (açıksa kurulum ekranının üstünde)
            OdulDuvariYenile(kurulumDoc.rootVisualElement);   // u189: ödül duvarı (ana menüden; Arayuz/UiAlbum.cs)
        }

        bool KurulumKokKur()
        {
            var root = kurulumDoc.rootVisualElement;
            if (root == null) return false;
            GameSounds.ButonSesiBagla(root);   // u162: düğme tıklama sesi
            var stil = Resources.Load<StyleSheet>("UI/Arayuz/Kurye");
            if (stil != null) root.styleSheets.Add(stil);
            else Debug.LogError("Arayüz stili bulunamadı: Resources/UI/Arayuz/Kurye.uss");
            // u104: HUD v2 açıkken ana menü ve kurulum da açık temada (kurallar .hud-v2 altında; sınıf kök elemanda)
            var stilV2 = Resources.Load<StyleSheet>("UI/Arayuz/HudV2");
            if (stilV2 != null) root.styleSheets.Add(stilV2);
            kurulumV2 = HudV2;
            kurulumGarajSurum = AnaMenuGaraj.Surum + AnaMenuGorselleri.LogoSurum;   // u247: logo seçimi (yeni / eski) değişince de
            root.EnableInClassList("hud-v2", kurulumV2);
            var font = UITheme.UIFont;
            if (font != null) root.style.unityFontDefinition = new StyleFontDefinition(FontDefinition.FromFont(font));

            kurVurgular.Clear();
            kurSeritler.Clear();
            kurKayitImza = null;
            // 3D sahneli yeni oyun ekranı (UiKurulumSahne.cs: garaj ofisi, şirket rengi sahnede canlı). Görseller
            // (Resources/UI/Kurulum) yoksa false döner ve aşağıdaki eski düz görünüm kurulur.
            if (KsKokKur(root)) { AnaMenuKur(root); return true; }
            var kok = U.El(root, "kurulum-zemin");
            kurSeritler.Add(U.Gecirgen(kok, "kurulum-serit"));

            // Üst: başlık ve hikâye
            var ust = U.El(kok, "kurulum-ust");
            // u97: yeni şirket ekranına kayıtlar ekranından gelinir; geri dönüş (Esc de döner: GameUI.OnGUI)
            U.Dugme(ust, Dil.L("← Kayıtlar"), () => AnaEkranaGec(AnaEkran.Kayitlar), "anamenu-geri");
            var basliklar = U.Gecirgen(ust, "kurulum-ust-yazilar");
            U.Kalin(basliklar, Dil.L("ORDER PLEASE · YENİ OYUN"), "masa-etiket", "kurulum-ust-etiket");
            U.Kalin(basliklar, Dil.L("Kurye Şirketini Kur"), "kurulum-baslik");
            kurHikaye = U.Yazi(basliklar, "", "kurulum-hikaye");
            bool gelistirici = Application.isEditor || Debug.isDebugBuild;
            if (gelistirici) U.Dugme(ust, Dil.L("Geliştirici testi"), () => testBolumuAcik = true, "kucuk-dg", "kurulum-gelistirici");

            // Orta: solda kayıtlar ve tecrübe, sağda iki kutuluk form
            var orta = U.El(kok, "kurulum-orta");
            var sol = KurKaydir(orta, "kurulum-sol");
            kurHata = U.Yazi(sol, "", "kurulum-hata");
            TecrubeKutusuKur(sol);   // UiRozetPanosu.cs
            NasilKutusuKur(sol);
            var form = KurKaydir(orta, "kurulum-form");
            var sira = U.El(form, "kurulum-form-sira");
            SirketKutusuKur(sira);
            OyunKutusuKur(sira);

            // Alt şerit: kayıt yuvası ve başlat
            var alt = U.El(kok, "kurulum-alt");
            var altIc = U.El(alt, "kurulum-alt-ic");
            var yuva = U.El(altIc, "kurulum-yuva");
            U.Kalin(yuva, Dil.L("YENİ OYUNUN KAYIT YUVASI"), "masa-etiket");
            var yuvalar = new string[SaveSystem.SlotCount];
            for (int i = 0; i < yuvalar.Length; i++) yuvalar[i] = Dil.F("{0}. yuva", i + 1);
            kurYuva = KurSecimKur(yuva, yuvalar, i => newGameSlot = i, false, 0);
            kurYuvaUyari = U.Yazi(altIc, "", "kurulum-yuva-uyari");
            U.Gecirgen(altIc, "esnek");
            kurBaslaAlt = KurVurguDugme(altIc, Dil.L("Şirketi Kur ve Başla"), "", KurulumBasla, false, "kurulum-dg", "kurulum-basla").alt;

            // Pencereler (ekranın üstünde)
            kurNasilPerde = NasilPenceresiKur(kok);
            kurTestPerde = gelistirici ? TestPenceresiKur(kok) : null;

            // u97: ana menü, kayıtlar ve ayarlar ekranları (UiAnaMenu.cs); kayıt listesi (kurKayitKap) kayıtlar ekranında
            AnaMenuKur(root);

            kurulumKok = kok;
            return true;
        }

        void KurulumKaldir()
        {
            if (kurulumDoc == null) return;
            Destroy(kurulumDoc.gameObject);
            if (kurulumPanel != null) Destroy(kurulumPanel);
            kurulumDoc = null;
            kurulumPanel = null;
            kurulumKok = null;
            ky = null;
            panoPerde = null;
            panoIpucu = null;
            panoAcik = false;
            onizZemin = null;
            onizArma = null;
            onizKenar = new Color(-1f, 0f, 0f);
            kurSimgeKutular.Clear();
            kurDesenKutular.Clear();
            kurSekilKutular.Clear();
            kurSekme = null;
            KsSifirla();   // 3D sahne (UiKurulumSahne.cs)
            kurNasilPerde = null;
            kurTestPerde = null;
            kurNasilAcik = false;
            testBolumuAcik = false;     // ana menüye dönünce test penceresi kendiliğinden açılmasın
            kurKayitImza = null;
            kurVurgular.Clear();
            kurSeritler.Clear();
            Array.Clear(kurulumRenkler, 0, kurulumRenkler.Length);
            Array.Clear(kurOzelRenk, 0, kurOzelRenk.Length);
            Array.Clear(kurOtoRenk, 0, kurOtoRenk.Length);
            Array.Clear(kurOtoHarf, 0, kurOtoHarf.Length);
            setupSaveChecked = false;   // ana menüye dönülürse kayıtlar yeniden okunur
            AnaMenuKaldir();            // u97: bir dahaki sefere ana menüden başlar (UiAnaMenu.cs)
        }

        // ------------------------------------------------------------------ her kare: değerler

        void KurulumYaz()
        {
            if (!setupSaveChecked)
            {
                setupSaveChecked = true;
                setupSave = null;
                for (int i = 0; i < SaveSystem.SlotCount; i++)
                {
                    slotSaves[i] = SaveSystem.ReadSave(i);
                    if (slotSaves[i] != null && setupSave == null) setupSave = slotSaves[i];
                }
                if (newGameSlot < 0) { int bos = SaveSystem.FirstEmptySlot(); newGameSlot = bos >= 0 ? bos : SaveSystem.Slot; }
            }
            // u98: kurulumda gösterilen tecrübe, rozetler ve başlangıç kasası yeni oyunun yuvasınınki
            if (anaEkran == AnaEkran.Kurulum && newGameSlot >= 0 && !panoAcik) Tecrube.YuvayaGec(newGameSlot);
            if (!setupDifficultyLoaded)
            {
                setupDifficultyLoaded = true;
                setupDifficulty = Difficulty.LastChoice;
            }

            Senaryo.Secili = (Senaryo.Tur)setupSenaryo;   // u83: kasa ve hikâye metinleri seçili oyun türüne göre (sıfırdan başlangıç Klasik'te)

            // Sol sütun
            bool hata = !string.IsNullOrEmpty(GameBootstrap.LastLoadError);
            U.Goster(kurHata, hata);
            if (hata) U.Metin(kurHata, GameBootstrap.LastLoadError);
            KayitlariYenile();
            TecrubeKutusuYenile();   // u88: harcama rozet panosunda (UiRozetPanosu.cs)

            // Hikâye
            var gb = GameBootstrap.I;
            long borc = Math.Max(gb.familyLoanTotal, gb.familyLoanAmount);
            long toplamBorc = (long)Mathf.Round(borc * (1f + (FamilyLoan.I != null ? FamilyLoan.I.faizOrani : 0.08f)) / 1000f) * 1000;
            if (Tecrube.Sifirdan)
                U.Metin(kurHikaye,
                        Dil.F("Yıllarca {0}'te kuryelik yaptın. Banka kredi vermedi; cebindeki {1} ve ", FamilyLoan.EskiSirket, Ft(gb.BaslangicKasasi(setupDifficulty))) +
                        Dil.L("kendi bisikletinle kendi kurye şirketini kuruyorsun. İlk paketleri sen taşıyacaksın. Her birkaç günde bir fatura gelecek ve ") +
                        Dil.L("her seferinde büyüyecek; batarsan faturalara ödediğin para tecrübe puanı olur, yeni şirketin daha güçlü başlar. ") +
                        Dil.L("Eski patronun artık rakiplerinden biri."));
            else
                U.Metin(kurHikaye,
                        Dil.F("Yıllarca {0}'te kuryelik yaptın. Şimdi {1}'tan aldığın {2} girişimci kredisiyle kendi kurye ", FamilyLoan.EskiSirket, FamilyLoan.Banka, Ft(borc)) +
                        Dil.L("şirketini kuruyorsun. ") +
                        (borc > gb.BaslangicKasasi(setupDifficulty) ? Dil.F("Kuruluş masraflarından sonra kasada {0} kalıyor. ", Ft(gb.BaslangicKasasi(setupDifficulty))) : "") +
                        Dil.F("Krediyi faiziyle ({0}) Temmuz sonuna kadar ayda ~{1} taksitle geri ödemen gerekiyor; ", Ft(toplamBorc), Ft(toplamBorc / 5)) +
                        Dil.L("eski patronun artık rakiplerinden biri."));

            // Şirketin: sekmeler, renk kutuları, arma seçenekleri, özel renk, önizleme
            KurSecimBoya(kurSekme, kurSirketSekme);
            U.Goster(kurSekmeRenkler, kurSirketSekme == 0);
            U.Goster(kurSekmeArma, kurSirketSekme == 1);
            for (int h = 0; h < RenkTuru; h++)
            {
                Color c = KurRenk(h);
                bool oto = RenkOtomatik(h);   // otomatik zemin / desen rengi: ne hazır renk ne özel renk seçili, "A" kutusu seçili
                bool hazirRenk = false;
                for (int i = 0; i < Presets.Length; i++)
                {
                    var kutu = kurulumRenkler[h * Presets.Length + i];
                    if (kutu == null) continue;   // tek sıralı palette (zemin / desen) ikinci sıra yok: o renkler "özel" sayılır
                    bool sec = !oto && Benzer(Presets[i], c);
                    hazirRenk |= sec;
                    U.Sinif(kutu, "secili", sec);
                }
                var ozel = kurOzelRenk[h];
                if (ozel != null)
                {
                    bool ozelSecili = !hazirRenk && !oto;
                    U.Sinif(ozel, "secili", ozelSecili);
                    U.Sinif(ozel, "acik", kurOzelAcik && editingColor == h);
                    if (ozelSecili) U.Zemin(ozel, c); else ZeminSil(ozel);
                }
                var otoKutu = kurOtoRenk[h];
                if (otoKutu != null)
                {
                    // "A" kutusu otomatik rengi gösterir (ana / ikincil renk değiştikçe değişir); harfi zemine göre açık / koyu
                    Color otoRenk = U.A(h == RenkZemin ? primary : secondary, 1f);
                    U.Sinif(otoKutu, "secili", oto);
                    U.Zemin(otoKutu, otoRenk);
                    float parlaklik = 0.299f * otoRenk.r + 0.587f * otoRenk.g + 0.114f * otoRenk.b;
                    U.Renk(kurOtoHarf[h], parlaklik > 0.55f ? new Color(0.12f, 0.12f, 0.14f) : new Color(0.97f, 0.97f, 0.97f));
                }
            }
            U.Goster(kurOzel, kurOzelAcik);
            if (kurOzelAcik)
            {
                Color c = KurRenk(editingColor);
                U.Metin(kurOzelBaslik, editingColor == 0 ? Dil.L("ÖZEL RENK · ANA RENK")
                                     : editingColor == 1 ? Dil.L("ÖZEL RENK · İKİNCİL RENK")
                                     : editingColor == 2 ? Dil.L("ÖZEL RENK · SİMGE RENGİ")
                                     : editingColor == RenkZemin ? Dil.L("ÖZEL RENK · ZEMİN RENGİ") : Dil.L("ÖZEL RENK · DESEN RENGİ"));
                for (int k = 0; k < 3; k++)
                {
                    float v = Mathf.Clamp01(k == 0 ? c.r : k == 1 ? c.g : c.b);
                    if (Mathf.Abs(kurKanal[k].value - v) > 1e-4f) kurKanal[k].SetValueWithoutNotify(v);
                    U.Metin(kurKanalDeger[k], Mathf.RoundToInt(v * 255f).ToString());
                }
            }
            ArmaSecenekleriYenile();
            OnizlemeYenile();
            KsYaz();   // 3D sahne: boyanan katmanlar ve tabela (UiKurulumSahne.cs)

            // Oyun: zorluk, tür, anlatıcı
            KurSecimBoya(kurZorluk, Array.IndexOf(Difficulty.Levels, setupDifficulty));
            U.Metin(kurZorlukYazi, Difficulty.Description(setupDifficulty));
            KurSecimBoya(kurTur, setupSenaryo);
            string ek = setupSenaryo == (int)Senaryo.Tur.GunlukMeydan ? Dil.F(" Bugünün şehri: #{0}.", Senaryo.BugununTohumu()) : "";
            U.Metin(kurTurYazi, Senaryo.Aciklamalar[setupSenaryo] + ek);
            KurSecimBoya(kurAnlatici, setupAnlatici);
            U.Metin(kurAnlaticiYazi, Anlatici.Aciklamalar[setupAnlatici] + Dil.L(" Oyun sırasında Ayarlar'dan değiştirilebilir."));

            // Alt şerit: kayıt yuvası
            for (int i = 0; i < kurYuva.ogeler.Count; i++)
                U.Metin(kurYuva.ogeler[i], Dil.F("{0}. yuva", i + 1) + (slotSaves[i] != null ? Dil.L(" (dolu)") : ""));
            KurSecimBoya(kurYuva, newGameSlot);
            bool ustuneYazar = newGameSlot >= 0 && slotSaves[newGameSlot] != null;
            U.Goster(kurYuvaUyari, ustuneYazar);
            if (ustuneYazar)
                U.Metin(kurYuvaUyari, Dil.F("{0}. yuvadaki \"{1}\" kaydı, yeni oyun ilk kez kaydedilince silinir.", newGameSlot + 1, slotSaves[newGameSlot].companyName));
            U.Metin(kurBaslaAlt, newGameSlot >= 0 ? Dil.F("{0}. yuvaya kaydedilir", newGameSlot + 1) : "");

            // Pencereler
            U.Goster(kurNasilPerde, kurNasilAcik);
            if (kurTestPerde != null)
            {
                U.Goster(kurTestPerde, testBolumuAcik);
                if (testBolumuAcik && ky != null)
                {
                    ky.Basla();
                    TestBolumu(ky);
                    ky.Bitir();
                }
            }

            // Şirket rengi: üst şerit, pencere şeritleri, ana düğmeler
            foreach (var s in kurSeritler) U.Zemin(s, primary);
            foreach (var v in kurVurgular) KurVurguBoya(v);

            AnaMenuYaz();   // u97: hangi ekranın görüneceği, ana menü ve ayarlar (UiAnaMenu.cs)
        }

        /// <summary>Prestij: marka puanı ve kalıcı geliştirmeler (önceki şirketlerin satışından).</summary>
        void MarkaBolumu(Yazici y)
        {
            var v = Marka.Veri;
            y.KartBasla();
            y.Baslik(Dil.F("Marka · {0} harcanabilir puan", v.puan));
            y.Kucuk(Dil.F("{0} şirket sattın", v.satilan) + (string.IsNullOrEmpty(v.sonSirket) ? "" : Dil.F(" (son: {0})", v.sonSirket)) +
                    Dil.F(". Yeni Klasik oyunun {0} şehrinde kurulur: daha çok sipariş, daha güçlü rakipler. ", Marka.Sehirler[Marka.SiradakiSehir]) +
                    Dil.F("Satılan her şirket komisyon gelirini kalıcı %5 artırır (şu an ×{0:0.00}).", Marka.GelirCarpani));
            var perkler = (MarkaPerk[])Enum.GetValues(typeof(MarkaPerk));
            foreach (var p in perkler)
            {
                int lv = v.seviye[(int)p], maks = Marka.PerkMaks[(int)p];
                y.KV($"{Marka.PerkAdlari[(int)p]} ({lv}/{maks})", Marka.PerkEtkisi(p, lv));
                if (lv < maks)
                {
                    int bedel = Marka.PerkBedeli(p);
                    var perk = p;
                    y.Dugme(Dil.F("Yükselt: {0} — {1} puan", Marka.PerkEtkisi(p, lv + 1), bedel), () => Marka.PerkAl(perk), v.puan >= bedel, "kucuk-dg");
                }
            }
            y.KartBitir();
        }

        void KurulumBasla()
        {
            Difficulty.Level = setupDifficulty;
            Difficulty.LastChoice = setupDifficulty;
            Senaryo.Secili = (Senaryo.Tur)setupSenaryo;
            Anlatici.Secili = (Anlatici.Tur)setupAnlatici;
            KurulumProfilEsitle();   // ad, renkler, arma → CompanyProfile
            if (newGameSlot >= 0) SaveSystem.Slot = newGameSlot;
            deferred = () => YuklemePerdesi.Baslat(() => GameBootstrap.I.StartGame(), ArmaVeri.Simdiki);   // u143: yükleme ekranı
        }

        /// <summary>Bu renk otomatik mi: yalnız armanın zemin (3) ve desen (4) rengi otomatik olabilir (alfa 0 = ana / ikincil renk).</summary>
        bool RenkOtomatik(int hangi) =>
            hangi == RenkZemin ? armaZeminRenk.a <= 0.01f : hangi == RenkDesen && armaDesenRenk.a <= 0.01f;

        /// <summary>
        /// Kurulumda seçilen renk: 0 ana, 1 ikincil, 2 armanın simge rengi, 3 armanın zemin rengi, 4 armanın desen rengi (son ikisi
        /// otomatikken ana / ikincil renk: özel renk kaydırıcıları oradan başlar).
        /// </summary>
        Color KurRenk(int hangi) =>
            hangi == 0 ? primary : hangi == 1 ? secondary : hangi == 2 ? armaRenk
            : hangi == RenkZemin ? (RenkOtomatik(RenkZemin) ? primary : U.A(armaZeminRenk, 1f))
            : RenkOtomatik(RenkDesen) ? secondary : U.A(armaDesenRenk, 1f);

        /// <summary>Kurulumda seçilmekte olan arma (önizleme ve seçenek kutuları bununla boyanır).</summary>
        ArmaVeri KurArma => new ArmaVeri
        {
            simge = armaSimge, desen = armaDesen, sekil = armaSekil, ana = primary, ikincil = secondary, simgeRenk = armaRenk, ad = companyName,
            zeminRenk = armaZeminRenk, desenRenk = armaDesenRenk,
        };

        /// <summary>
        /// Kurulumdaki seçimleri (ad, renkler, arma) CompanyProfile'a yazar; bir şey değiştiyse CompanyProfile.Degisti() (marka
        /// dokuları ve 3D sahne yenilensin). Her kare çağrılır: değişmediyse dokunmaz. Ad boşken varsayılan ad yazılır
        /// (oyun da o adla kurulur).
        /// </summary>
        void KurulumProfilEsitle()
        {
            string ad = companyName.Trim();
            if (string.IsNullOrEmpty(ad)) ad = Dil.L("Swift Courier");
            if (CompanyProfile.Name == ad && CompanyProfile.Primary == primary && CompanyProfile.Secondary == secondary &&
                CompanyProfile.ArmaSimge == armaSimge && CompanyProfile.ArmaDesen == armaDesen && CompanyProfile.ArmaSekil == armaSekil &&
                CompanyProfile.ArmaRenk == armaRenk && CompanyProfile.ArmaZeminRenk == armaZeminRenk &&
                CompanyProfile.ArmaDesenRenk == armaDesenRenk) return;
            CompanyProfile.Name = ad;
            CompanyProfile.Primary = primary;
            CompanyProfile.Secondary = secondary;
            CompanyProfile.ArmaSimge = armaSimge;
            CompanyProfile.ArmaDesen = armaDesen;
            CompanyProfile.ArmaSekil = armaSekil;
            CompanyProfile.ArmaRenk = armaRenk;
            CompanyProfile.ArmaZeminRenk = armaZeminRenk;
            CompanyProfile.ArmaDesenRenk = armaDesenRenk;
            CompanyProfile.Degisti();
        }

        // ------------------------------------------------------------------ ortak parçalar

        static ScrollView KurKaydir(VisualElement ust, string sinif)
        {
            var k = new ScrollView(ScrollViewMode.Vertical);
            k.AddToClassList("kaydir");
            k.AddToClassList(sinif);
            k.horizontalScrollerVisibility = ScrollerVisibility.Hidden;
            ust.Add(k);
            return k;
        }

        /// <summary>
        /// Seçenek grubu. karo = false: tek satırlık şerit (zorluk, anlatıcı, yuva); karo = true: satır başına
        /// <paramref name="satirBasina"/> karo (oyun türü; flex-wrap yerine ayrı satır kapları, bkz. Yazici.KutuSutun).
        /// </summary>
        static KurSecim KurSecimKur(VisualElement ust, IList<string> adlar, Action<int> yaz, bool karo, int satirBasina)
        {
            var s = new KurSecim { karo = karo };
            s.kok = karo ? U.El(ust, "kurulum-karolar") : U.El(ust, "secenekler", "kurulum-seg");
            VisualElement satir = s.kok;
            for (int i = 0; i < adlar.Count; i++)
            {
                int k = i;
                bool satirBasi = karo && satirBasina > 0 && i % satirBasina == 0;
                if (satirBasi) satir = U.El(s.kok, "kurulum-karo-sira");
                var l = U.Kalin(satir, adlar[i], karo ? "kurulum-karo" : "secenek");
                if (satirBasi) l.AddToClassList("ilk");
                U.Tikla(l, () => yaz(k));
                s.ogeler.Add(l);
            }
            return s;
        }

        /// <summary>Seçili olanı şirket rengine boyar (şerit: dolu zemin; karo: saydam zemin ve renkli çerçeve). Değişmediyse dokunmaz.</summary>
        void KurSecimBoya(KurSecim s, int secili)
        {
            if (s.sonSecili == secili && s.sonAna == primary && s.sonIkincil == secondary) return;
            s.sonSecili = secili;
            s.sonAna = primary;
            s.sonIkincil = secondary;
            Color cizgi = U.Okunur(primary);
            bool satirIci = !ksAktif;   // 3D sahneli ekranda seçili olan sıcak vurguyla (Kurulum3D.uss), şirket rengiyle değil
            for (int i = 0; i < s.ogeler.Count; i++)
            {
                var l = s.ogeler[i];
                bool sec = i == secili && satirIci;
                l.EnableInClassList("secili", i == secili);
                if (sec && s.karo)
                {
                    l.style.backgroundColor = U.A(primary, 0.2f);
                    l.style.borderTopColor = cizgi;
                    l.style.borderBottomColor = cizgi;
                    l.style.borderLeftColor = cizgi;
                    l.style.borderRightColor = cizgi;
                }
                else if (sec)
                {
                    l.style.backgroundColor = primary;
                    l.style.color = secondary;
                }
                else
                {
                    l.style.backgroundColor = StyleKeyword.Null;
                    l.style.color = StyleKeyword.Null;
                    if (s.karo)
                    {
                        l.style.borderTopColor = StyleKeyword.Null;
                        l.style.borderBottomColor = StyleKeyword.Null;
                        l.style.borderLeftColor = StyleKeyword.Null;
                        l.style.borderRightColor = StyleKeyword.Null;
                    }
                }
            }
        }

        /// <summary>
        /// Şirket renginde düğme: üstte yazı, isteğe bağlı küçük ikinci satır (alt = null ise yok). Renk KurVurguBoya ile her kare
        /// seçili renge çekilir (satır içi zemin USS'teki :hover'ı ezdiği için üstüne gelme de burada tutulur).
        /// </summary>
        KurVurgu KurVurguDugme(VisualElement ust, string metin, string alt, Action tik, bool kayit, params string[] siniflar)
        {
            var b = new Button(tik);
            b.AddToClassList("dg");
            foreach (var s in siniflar) if (!string.IsNullOrEmpty(s)) b.AddToClassList(s);
            b.focusable = false;
            b.RegisterCallback<ClickEvent>(e => e.StopPropagation());
            b.text = "";
            var v = new KurVurgu { d = b, kayit = kayit };
            v.yazi = U.Kalin(b, metin, "kurulum-dg-yazi");
            if (alt != null) v.alt = U.Yazi(b, alt, "kurulum-dg-alt");
            b.RegisterCallback<PointerEnterEvent>(_ => v.ust = true);
            b.RegisterCallback<PointerLeaveEvent>(_ => v.ust = false);
            ust.Add(b);
            kurVurgular.Add(v);
            KurVurguBoya(v);
            return v;
        }

        void KurVurguBoya(KurVurgu v)
        {
            U.Zemin(v.d, v.ust ? Color.Lerp(primary, Color.white, 0.15f) : primary);
            U.Renk(v.yazi, secondary);
            if (v.alt != null) U.Renk(v.alt, U.A(secondary, 0.8f));
        }

        /// <summary>Ekranın üstünde açılan pencere: perde, ortada kart, başlık şeridi ve Kapat; gövde kaydırılır. Kapalı kurulur.</summary>
        VisualElement KurPencere(VisualElement ust, string baslik, string altBaslik, Action kapat, out ScrollView govde)
        {
            var perde = U.El(ust, "kurulum-perde");
            perde.RegisterCallback<ClickEvent>(e => e.StopPropagation());
            var kart = U.El(perde, "modal-kart", "kurulum-pencere");
            var bas = U.El(kart, "masa-bas");
            kurSeritler.Add(U.Gecirgen(bas, "olay-serit"));
            var yazilar = U.Gecirgen(bas, "masa-bas-yazilar");
            U.Kalin(yazilar, baslik, "masa-bas-baslik");
            if (!string.IsNullOrEmpty(altBaslik)) U.Yazi(yazilar, altBaslik, "masa-bas-alt");
            U.Dugme(bas, Dil.L("Kapat"), kapat, "kurulum-kapat");
            govde = KurKaydir(kart, "kurulum-pencere-govde");
            U.Goster(perde, false);
            return perde;
        }

        // ------------------------------------------------------------------ sol sütun: kayıtlı oyunlar, nasıl oynanır

        /// <summary>
        /// Kayıtlı oyunlar: her yuva bir kart (şirketin arması, ad, gün ve kasa, kayıt zamanı), altında Devam et ve Sil.
        /// En yeni kaydın "Devam et"i şirket renginde. Yalnız imza (kayıtlar, silme / eski sürüm onayı) değişince yeniden kurulur.
        /// </summary>
        /// <summary>
        /// u98: yuvanın tecrübesi (kendi puanı ve rozetleri): kayıtlar ekranında her yuvanın satırında puan ve "Rozetler" düğmesi.
        /// Tecrübesi olmayan yuvada bir şey çizmez (false döner).
        /// </summary>
        bool YuvaTecrubesi(VisualElement ust, int slot)
        {
            var t = Tecrube.Oku(slot);
            if (t == null || (t.puan <= 0 && t.toplamPuan <= 0)) return false;
            var kap = U.Gecirgen(ust, "kurulum-kayit-tecrube");
            U.Simge(kap, Icons.Kind.Star, Color.white, 16f);
            U.Kalin(kap, Dil.F("{0} tecrübe", t.puan), "kurulum-kayit-tecrube-yazi");
            U.Dugme(kap, Dil.L("Rozetler"), () =>
            {
                if (!MasaTikSerbest()) return;
                Tecrube.YuvayaGec(slot);
                panoAcik = true;
                panoSifirlaOnay = false;
            }, "kucuk-dg", "kurulum-kayit-rozetler");
            return true;
        }

        void KayitlariYenile()
        {
            if (kurKayitKap == null) return;   // u97: liste kayıtlar ekranında (UiAnaMenu.cs), boş yuvalar da görünür

            var sb = new System.Text.StringBuilder();
            sb.Append(confirmDeleteSlot).Append('|').Append(confirmOldSlot).Append('|').Append(Tecrube.Yuva).Append(Tecrube.Veri.puan);
            for (int i = 0; i < SaveSystem.SlotCount; i++)
            {
                var sd = slotSaves[i];
                sb.Append('|');
                if (sd == null) continue;
                sb.Append(SaveSystem.Summary(sd)).Append(SaveSystem.IsOld(sd) ? 'e' : 'y')
                  .Append(ColorUtility.ToHtmlStringRGB(sd.primary)).Append(ColorUtility.ToHtmlStringRGB(sd.secondary))
                  .Append(sd.armaVar ? 'a' : '-').Append(sd.armaSimge).Append('.').Append(sd.armaDesen).Append('.').Append(sd.armaSekil).Append(ColorUtility.ToHtmlStringRGB(sd.armaRenk))
                  .Append(ColorUtility.ToHtmlStringRGBA(sd.armaZeminRenk)).Append(ColorUtility.ToHtmlStringRGBA(sd.armaDesenRenk));
            }
            string imza = sb.ToString();
            if (imza == kurKayitImza) return;
            kurKayitImza = imza;

            kurKayitKap.Clear();
            kurVurgular.RemoveAll(v => v.kayit);
            // u196: giriş görselleri varsa cam temalı kartlar (UiAnaMenu.cs → KayitKartlariCam); aşağısı görsel yokken eski düz liste
            if (amCam) { KayitKartlariCam(); return; }
            U.Kalin(kurKayitKap, Dil.L("KAYITLI OYUNLAR"), "masa-etiket", "kurulum-liste-baslik");

            int enYeni = -1;   // kayıt zamanı "yyyy-MM-dd HH:mm": sıralı karşılaştırma yeter
            for (int i = 0; i < SaveSystem.SlotCount; i++)
            {
                if (slotSaves[i] == null) continue;
                if (enYeni < 0 || string.CompareOrdinal(slotSaves[i].savedAt ?? "", slotSaves[enYeni].savedAt ?? "") > 0) enYeni = i;
            }

            for (int i = 0; i < SaveSystem.SlotCount; i++)
            {
                int slot = i;
                var sd = slotSaves[i];
                if (sd == null)
                {
                    var bos = U.El(kurKayitKap, "kurulum-kayit", "bos");
                    U.Yazi(bos, Dil.F("{0}. yuva", i + 1), "kurulum-kayit-yuva");
                    U.Yazi(bos, Dil.L("boş"), "kurulum-kayit-bos-yazi");
                    if (confirmDeleteSlot == i)
                    {
                        // u98: kaydı olmayan ama tecrübesi kalan yuva: tecrübeyi de sil
                        U.Yazi(bos, Dil.L("Bu yuvanın tecrübesi ve rozetleri silinsin mi?"), "kurulum-kayit-soru");
                        U.Dugme(bos, Dil.L("Evet, sıfırla"), () =>
                        {
                            if (!MasaTikSerbest()) return;
                            deferred = () => { Tecrube.YuvayiSifirla(slot); confirmDeleteSlot = -1; kurKayitImza = null; };
                        }, "ilk", "tehlike");
                        U.Dugme(bos, Dil.L("Vazgeç"), () => confirmDeleteSlot = -1);
                        continue;
                    }
                    if (YuvaTecrubesi(bos, slot))   // u98: kaydı gitse de yuvanın tecrübesi kalır; istenirse sıfırlanır
                        U.Dugme(bos, Dil.L("Sıfırla"), () => { if (MasaTikSerbest()) confirmDeleteSlot = slot; }, "kucuk-dg", "kurulum-sil");
                    // u97: boş yuvada yeni şirket kur (yeni oyun bu yuvaya kaydedilir)
                    U.Dugme(bos, Dil.L("+ Yeni oyun"), () =>
                    {
                        if (!MasaTikSerbest()) return;
                        newGameSlot = slot;
                        AnaEkranaGec(AnaEkran.Kurulum);
                    }, "ilk", "anamenu-yeni");
                    continue;
                }
                bool eski = SaveSystem.IsOld(sd);
                var kart = U.El(kurKayitKap, "kurulum-kayit");
                var ustSira = U.Gecirgen(kart, "kurulum-kayit-ust");
                string ad = string.IsNullOrEmpty(sd.companyName) ? "?" : sd.companyName;
                var rozet = UiArma.Kur(ustSira, "kurulum-kayit-rozet");   // kaydın kendi arması (CompanyProfile değil)
                rozet.pickingMode = PickingMode.Ignore;
                UiArma.Boya(rozet, ArmaVeri.Kayittan(sd));
                var metin = U.Gecirgen(ustSira, "kurulum-kayit-metin");
                U.Kalin(metin, ad, "kurulum-kayit-ad");
                U.Yazi(metin, Dil.F("{0}. gün ({1}) · kasa {2}", sd.companyDay, KayitTarihi(sd), (sd.economy != null ? Ft(sd.economy.money) : "?")), "kurulum-kayit-alt");
                U.Yazi(metin, Dil.F("{0}. yuva · kaydedildi: {1}", i + 1, sd.savedAt), "kurulum-kayit-alt", "minik");
                if (eski) U.Cip(ustSira, Dil.L("ESKİ SÜRÜM"), U.Uyari);
                YuvaTecrubesi(ustSira, slot);   // u98

                var dugmeler = U.Gecirgen(kart, "kurulum-kayit-dugmeler");
                if (confirmDeleteSlot == i)
                {
                    var tv = Tecrube.Oku(slot);
                    U.Yazi(dugmeler, tv != null && (tv.puan > 0 || tv.toplamPuan > 0)
                        ? Dil.F("Kayıt ve bu yuvanın tecrübesi ({0} puan, rozetler) silinsin mi?", tv.puan) : Dil.L("Bu kayıt silinsin mi?"), "kurulum-kayit-soru");
                    U.Dugme(dugmeler, Dil.L("Evet, sil"), () =>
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
                    }, "ilk", "tehlike");
                    U.Dugme(dugmeler, Dil.L("Vazgeç"), () => confirmDeleteSlot = -1);
                }
                else
                {
                    bool sor = eski && confirmOldSlot != slot;
                    string devamYazi = sor || !eski ? Dil.L("Yükle") : Dil.L("Yine de aç");
                    Action devam = () =>
                    {
                        if (!MasaTikSerbest()) return;   // eski kayıtta "Devam et"in çift tıkı "Yine de aç" sayılmasın
                        if (sor) { confirmOldSlot = slot; return; }
                        deferred = () => YuklemePerdesi.Baslat(() =>   // u143: yükleme ekranı
                        {
                            confirmOldSlot = -1;
                            SaveSystem.Slot = slot;
                            if (!GameBootstrap.I.LoadGame()) setupSaveChecked = false;
                        }, PerdeSirketi(slotSaves[slot]));
                    };
                    if (i == enYeni) KurVurguDugme(dugmeler, devamYazi, null, devam, true, "kurulum-dg", "kurulum-devam");
                    else U.Dugme(dugmeler, devamYazi, devam, "ilk", "kurulum-devam");
                    U.Dugme(dugmeler, Dil.L("Sil"), () => { if (MasaTikSerbest()) confirmDeleteSlot = slot; }, "kurulum-sil");
                }
                if (confirmOldSlot == i)
                    U.Yazi(kart, Dil.L("Bu kayıt oyunun eski bir sürümünden: o zamandan beri şehir planı ve bazı kurallar değişti. Açılır ama dükkanlar ve kuryeler ") +
                                 Dil.L("yanlış yerde çıkabilir, denge tutmayabilir. Yeni oyun önerilir; yine de açmak için \"Yine de aç\"a bas."),
                           "kurulum-kayit-uyari");
            }
        }

        void NasilKutusuKur(VisualElement ust)
        {
            // 3D sahneli ekranda yalnız düğme (geri düğmesinin yanında): sahnenin önü kapanmasın
            if (ksAktif) { U.Dugme(ust, Dil.L("Nasıl oynanır?"), () => kurNasilAcik = true, "ks-nasil"); return; }
            var k = U.El(ust, "kurulum-kutu");
            U.Kalin(k, Dil.L("İLK KEZ Mİ OYNUYORSUN?"), "masa-etiket");
            U.Yazi(k, Dil.L("Dükkanlarla anlaş, kurye al, siparişleri zamanında teslim ettir. Gerisi kısa rehberde."), "kurulum-not");
            U.Dugme(k, Dil.L("Nasıl oynanır?"), () => kurNasilAcik = true, "kurulum-tam");
        }

        VisualElement NasilPenceresiKur(VisualElement ust)
        {
            if (ksEvrak) return KsEvrakNasilKur(ust);   // evrak görünümü: aynı içerik, bilgilendirme yazısı kâğıdı (UiKurulumEvrak.cs)
            var perde = KurPencere(ust, Dil.L("Bu oyunda ne yapacaksın?"), Dil.L("Kısa rehber"), () => kurNasilAcik = false, out var govde);
            foreach (var m in NasilMaddeleri)
            {
                var s = U.Gecirgen(govde, "kurulum-madde");
                U.Gecirgen(s, "kurulum-madde-nokta");
                U.Yazi(s, m, "kurulum-madde-yazi");
            }
            U.Yazi(govde, Dil.L("Boşluk: duraklat · 1–8: hız · H: sipariş yoğunluğu · F10: fotoğraf modu · Esc: menü. Oyun her gece kendini kaydeder."),
                   "kurulum-kisayol");
            return perde;
        }

        // ------------------------------------------------------------------ "Şirketin": ad, renkler, arma, önizleme

        void SirketKutusuKur(VisualElement ust)
        {
            var k = U.El(ust, "kurulum-kutu", "kurulum-sutun");
            U.Kalin(k, Dil.L("Şirketin"), "kurulum-kutu-baslik");
            k.Add(OnizlemeKur());

            U.Kalin(k, Dil.L("ŞİRKET ADI"), "masa-etiket", "kurulum-alan");
            // Bir kez kurulur: yazarken odak kaybolmaz
            var ad = new TextField { maxLength = 24, value = companyName };
            ad.AddToClassList("kurulum-ad");
            ad.RegisterValueChangedCallback(e => companyName = e.newValue);
            k.Add(ad);

            // Sekmeler: renkler ve arma aynı anda sığmıyor (1456 × 819 ve küçük ekran); özel renk kutusu ikisinin de altında
            kurSekme = KurSecimKur(k, new[] { Dil.L("Renkler"), Dil.L("Arma") }, i =>
            {
                if (kurSirketSekme != i) kurOzelAcik = false;
                kurSirketSekme = i;
            }, false, 0);
            kurSekme.kok.AddToClassList("kurulum-sekmeler");

            kurSekmeRenkler = U.El(k, "kurulum-sekme");
            RenkSatiriKur(kurSekmeRenkler, 0, Dil.L("ANA RENK"));
            RenkSatiriKur(kurSekmeRenkler, 1, Dil.L("İKİNCİL RENK"));
            RenkSatiriKur(kurSekmeRenkler, 2, Dil.L("SİMGE RENGİ"));   // armadaki simgenin / harfin rengi

            kurSekmeArma = U.El(k, "kurulum-sekme");
            // armanın zemin ve desen rengi (şirket renklerinden bağımsız seçilebilir; "A" = otomatik): ızgaraların üstünde, tek sıra palet
            RenkSatiriKur(kurSekmeArma, RenkZemin, Dil.L("ZEMİN RENGİ"), Dil.L("Otomatik: ana renk"), RenkSirasi);
            RenkSatiriKur(kurSekmeArma, RenkDesen, Dil.L("DESEN RENGİ"), Dil.L("Otomatik: ikincil renk"), RenkSirasi);
            ArmaSecenekleriKur(kurSekmeArma);
            U.Goster(kurSekmeArma, false);

            // Özel renk: "+" kutusuyla açılır, hangi satırdan açıldıysa o rengi ayarlar
            kurOzel = U.El(k, "kurulum-ozel");
            kurOzelBaslik = U.Kalin(kurOzel, "", "masa-etiket");
            string[] kanallar = { Dil.L("Kırmızı"), Dil.L("Yeşil"), Dil.L("Mavi") };
            for (int i = 0; i < kanallar.Length; i++)
            {
                int kanal = i;
                var s = U.El(kurOzel, "yz-kaydir");
                U.Yazi(s, kanallar[i], "yz-kaydir-ad", "kurulum-kanal-ad");
                var kay = new Slider(0f, 1f);
                kay.AddToClassList("yz-slider");
                kay.focusable = false;
                kay.RegisterValueChangedCallback(ev => RenkKanali(kanal, ev.newValue));
                s.Add(kay);
                kurKanal[i] = kay;
                kurKanalDeger[i] = U.Kalin(s, "", "yz-kaydir-deger", "kurulum-kanal-deger");
            }
            U.Goster(kurOzel, false);
        }

        /// <summary>
        /// Bir rengin bölümü: başlık (sağında "+" = özel renk) ve iki sıra hazır renk (Presets, sıra başına RenkSirasi).
        /// hangi: 0 ana, 1 ikincil, 2 armanın simge rengi, 3 armanın zemin rengi, 4 armanın desen rengi.
        /// <paramref name="otoNot"/> verilirse (zemin / desen rengi) bu renk otomatik olabilir: başlıkta etiketin yanında o küçük not
        /// (dar sütunda sığmazsa "..." ile kırpılır) ve "+"nın solunda "A" kutusu (zemini o anki otomatik renk) olur; tıklanınca
        /// renk otomatiğe döner (alfa 0). <paramref name="kutuSayisi"/>: paletin kaç rengi gösterilir (0 = hepsi; RenkSirasi = tek sıra).
        /// </summary>
        void RenkSatiriKur(VisualElement ust, int hangi, string ad, string otoNot = null, int kutuSayisi = 0)
        {
            var bas = U.El(ust, "kurulum-alan", "kurulum-renk-bas");
            U.Kalin(bas, ad, "masa-etiket");
            if (string.IsNullOrEmpty(otoNot)) U.Gecirgen(bas, "esnek");
            else
            {
                U.Yazi(bas, otoNot, "kurulum-not", "kurulum-renk-not");   // kalan yeri doldurur ("esnek" yerine): kutular sağda kalır
                var oto = U.El(bas, "kurulum-renk", "otomatik");
                oto.style.marginRight = 6f;   // "+" ile arası (başlıktaki kutuların boşluğu USS'te 0)
                kurOtoHarf[hangi] = U.Kalin(oto, "A", "kurulum-renk-arti");   // dil:yok
                U.Tikla(oto, () =>
                {
                    if (hangi == RenkZemin) armaZeminRenk = new Color(0f, 0f, 0f, 0f);
                    else if (hangi == RenkDesen) armaDesenRenk = new Color(0f, 0f, 0f, 0f);
                    if (kurOzelAcik && editingColor == hangi) kurOzelAcik = false;   // açık özel renk kutusu otomatiği yeniden ezmesin
                });
                kurOtoRenk[hangi] = oto;
            }
            var ozel = U.El(bas, "kurulum-renk", "ozel");
            U.Kalin(ozel, "+", "kurulum-renk-arti");
            U.Tikla(ozel, () =>
            {
                if (!MasaTikSerbest()) return;   // çift tık açıp hemen kapatmasın
                if (kurOzelAcik && editingColor == hangi) kurOzelAcik = false;
                else { kurOzelAcik = true; editingColor = hangi; }
            });
            kurOzelRenk[hangi] = ozel;

            var kap = U.El(ust, "kurulum-renkler");
            VisualElement sira = null;
            int adet = kutuSayisi > 0 ? Mathf.Min(kutuSayisi, Presets.Length) : Presets.Length;
            for (int i = 0; i < adet; i++)
            {
                if (i % RenkSirasi == 0) sira = U.El(kap, "kurulum-renk-sira");
                var renk = Presets[i];
                var kutu = U.El(sira, "kurulum-renk");
                U.Zemin(kutu, renk);
                U.Tikla(kutu, () => { editingColor = hangi; RenkSec(renk); });
                kurulumRenkler[hangi * Presets.Length + i] = kutu;
            }
        }

        /// <summary>
        /// "Arma" sekmesi (simge rengi "Renkler" sekmesinde; zemin ve desen rengi sıraları bu sekmenin başında: RenkSatiriKur): simge ızgarası (ilk kutu şirketin baş harfi, sonra UiArma.Simgeler), şekil sırası
        /// (ilk kutu yuvarlak köşeli kare, sonra UiArma.Sekiller) ve desen ızgarası (ilk kutu düz).
        /// Her kutu küçük bir armadır: simge kutuları düz kare zeminde o simgeyi, şekil kutuları seçili desen ve simgeyle o şekli,
        /// desen kutuları kare zeminde seçili simgeyle o deseni gösterir (desen kırpılmadan görünsün; seçilen şekille birleşimi
        /// önizlemede); hepsi seçili renklerle boyanır (ArmaSecenekleriYenile).
        /// </summary>
        void ArmaSecenekleriKur(VisualElement ust)
        {
            kurSimgeKutular.Clear();
            kurDesenKutular.Clear();
            kurSekilKutular.Clear();
            kurSimgeBaslik = U.Kalin(ust, "", "masa-etiket", "kurulum-alan");
            // Simgeler çoğaldı: ızgara sabit boyda bir kaydırma alanında (USS: kurulum-arma-kaydir; yarım sıra görünür ki
            // devamı olduğu anlaşılsın), desenler hep altında kalır. Çubuk yok, tekerlekle kayar (panonun kendisi gibi); sona
            // gelince tekerlek panoya geçer. Seçili simge görünür yere kaydırılır (ArmaSecenekleriYenile).
            kurSimgeKaydir = KurKaydir(ust, "kurulum-arma-kaydir");
            kurSimgeKaydir.verticalScrollerVisibility = ScrollerVisibility.Hidden;
            kurSimgeKaydir.mouseWheelScrollSize = 40f;
            kurSimgeGorunen = int.MinValue;
            // Sıralar ayrı kaplarda (flex-wrap değil): dar sütunda da sıra başına kutu sayısı aynı kalır
            var simgeler = U.El(kurSimgeKaydir, "kurulum-arma-izgara");
            VisualElement sira = null;
            for (int i = -1; i < UiArma.SimgeSayisi; i++)
            {
                int simge = i;
                if ((i + 1) % SimgeSirasi == 0) sira = U.El(simgeler, "kurulum-arma-sira");
                kurSimgeKutular.Add(ArmaKutusuKur(sira, "simge", () => armaSimge = simge));
            }
            kurSekilBaslik = U.Kalin(ust, "", "masa-etiket", "kurulum-alan");
            var sekiller = U.El(ust, "kurulum-arma-izgara");
            for (int i = 0; i < UiArma.SekilSayisi; i++)
            {
                int sekil = i;
                if (i % SimgeSirasi == 0) sira = U.El(sekiller, "kurulum-arma-sira");
                kurSekilKutular.Add(ArmaKutusuKur(sira, "sekil", () => armaSekil = sekil));
            }
            kurDesenBaslik = U.Kalin(ust, "", "masa-etiket", "kurulum-alan");
            var desenler = U.El(ust, "kurulum-arma-izgara");
            for (int i = 0; i < UiArma.DesenSayisi; i++)
            {
                int desen = i;
                if (i % DesenSirasi == 0) sira = U.El(desenler, "kurulum-arma-sira");
                kurDesenKutular.Add(ArmaKutusuKur(sira, "desen", () => armaDesen = desen));
            }
        }

        /// <summary>Seçenek kutusu: seçiliyken çerçevesi yanan kap ("secili"), içinde küçük arma. Döndürdüğü: kap (kap[0] = arma).</summary>
        static VisualElement ArmaKutusuKur(VisualElement ust, string tur, Action sec)
        {
            var kutu = U.El(ust, "kurulum-arma-kutu", tur);
            var arma = UiArma.Kur(kutu, "kurulum-arma-secenek");
            arma.pickingMode = PickingMode.Ignore;
            U.Tikla(kutu, sec);
            return kutu;
        }

        void ArmaSecenekleriYenile()
        {
            if (kurSimgeBaslik == null) return;
            if (armaSimge >= UiArma.SimgeSayisi) armaSimge = -1;
            if (armaDesen < 0 || armaDesen >= UiArma.DesenSayisi) armaDesen = 0;
            if (armaSekil < 0 || armaSekil >= UiArma.SekilSayisi) armaSekil = 0;
            U.Metin(kurSimgeBaslik, Dil.L("SİMGE") + " · " + UiArma.SimgeAdi(armaSimge));
            U.Metin(kurSekilBaslik, Dil.L("ŞEKİL") + " · " + UiArma.SekilAdi(armaSekil));
            U.Metin(kurDesenBaslik, Dil.L("DESEN") + " · " + UiArma.DesenAdi(armaDesen));
            if (kurSirketSekme != 1) return;   // gizliyken boyanmaz
            var v = KurArma;
            for (int i = 0; i < kurSimgeKutular.Count; i++)
            {
                var kutu = kurSimgeKutular[i];
                U.Sinif(kutu, "secili", i - 1 == armaSimge);
                var s = v;
                s.simge = i - 1;
                s.desen = 0;
                s.sekil = 0;
                UiArma.Boya(kutu[0], s);
            }
            if (kurSimgeGorunen != armaSimge && kurSimgeKaydir != null && armaSimge + 1 < kurSimgeKutular.Count)
            {
                // seçili simge kaydırma alanının dışındaysa (kayıttan gelen seçim, yarım görünen sıra) içeri alınır; düzen
                // oturduktan sonra (sekme yeni açıldıysa bu karede boyu yok)
                kurSimgeGorunen = armaSimge;
                var alan = kurSimgeKaydir;
                var hedef = kurSimgeKutular[armaSimge + 1];
                alan.schedule.Execute(() => { if (hedef.panel != null && alan.Contains(hedef)) alan.ScrollTo(hedef); }).StartingIn(60);
            }
            for (int i = 0; i < kurSekilKutular.Count; i++)
            {
                var kutu = kurSekilKutular[i];
                U.Sinif(kutu, "secili", i == armaSekil);
                var k = v;
                k.sekil = i;
                UiArma.Boya(kutu[0], k);
            }
            for (int i = 0; i < kurDesenKutular.Count; i++)
            {
                var kutu = kurDesenKutular[i];
                U.Sinif(kutu, "secili", i == armaDesen);
                var d = v;
                d.desen = i;
                d.sekil = 0;
                UiArma.Boya(kutu[0], d);
            }
        }

        static bool Benzer(Color a, Color b) => Mathf.Abs(a.r - b.r) + Mathf.Abs(a.g - b.g) + Mathf.Abs(a.b - b.b) < 0.02f;

        void RenkSec(Color p)
        {
            p.a = 1f;
            if (editingColor == 0) primary = p;
            else if (editingColor == 1)
            {
                // Simge rengi ayrıca seçilmediyse (ikincil renkle aynıysa) ikincil rengi izler
                if (Benzer(armaRenk, secondary)) armaRenk = p;
                secondary = p;
            }
            else if (editingColor == 2) armaRenk = p;
            else if (editingColor == RenkZemin) armaZeminRenk = p;   // elle seçildi (alfa 1): otomatikten çıkar
            else armaDesenRenk = p;
        }

        void RenkKanali(int kanal, float v)
        {
            Color c = KurRenk(editingColor);
            if (kanal == 0) c.r = v; else if (kanal == 1) c.g = v; else c.b = v;
            RenkSec(c);
        }

        VisualElement OnizlemeKur()
        {
            onizZemin = U.El(null, "kurulum-onizleme");
            onizArma = UiArma.Kur(onizZemin, "kurulum-logo");
            onizArma.pickingMode = PickingMode.Ignore;
            var metin = U.El(onizZemin, "kurulum-oniz-metin");
            onizAd = U.Kalin(metin, "", "kurulum-oniz-ad");
            onizAlt = U.Yazi(metin, Dil.L("Kurye montu, çanta ve araçlar bu renklerde olacak"), "kurulum-oniz-alt");
            onizKurye = U.El(onizZemin, "kurulum-kurye");
            onizKuryeIc = U.El(onizKurye, "kurulum-kurye-ic");
            return onizZemin;
        }

        void OnizlemeYenile()
        {
            if (onizZemin == null) return;
            // 3D sahneli ekranda kart koyu camdan (Kurulum3D.uss): şirket rengi armada ve sağdaki rozette, ad krem
            if (ksAktif) ZeminSil(onizZemin); else U.Zemin(onizZemin, primary);
            UiArma.Boya(onizArma, KurArma);
            // Düz ekranda kartın zemini de ana renk: arma ikincil renkte çerçeveyle ayrılır (3D ekranda çerçeve USS'ten)
            if (!ksAktif && onizKenar != secondary)
            {
                onizKenar = secondary;
                onizArma.style.borderTopColor = onizArma.style.borderBottomColor =
                    onizArma.style.borderLeftColor = onizArma.style.borderRightColor = secondary;
            }
            U.Zemin(onizKurye, secondary);
            U.Zemin(onizKuryeIc, primary);
            U.Metin(onizAd, companyName.Trim());
            if (ksAktif) { RenkSil(onizAd); RenkSil(onizAlt); }
            else { U.Renk(onizAd, secondary); U.Renk(onizAlt, secondary); }
        }

        // ------------------------------------------------------------------ "Oyun": zorluk, oyun türü, anlatıcı

        void OyunKutusuKur(VisualElement ust)
        {
            var k = U.El(ust, "kurulum-kutu", "kurulum-sutun", "ikinci");
            U.Kalin(k, Dil.L("Oyun"), "kurulum-kutu-baslik");

            U.Kalin(k, Dil.L("ZORLUK"), "masa-etiket", "kurulum-alan", "ilk");
            var zorluklar = new string[Difficulty.Levels.Length];
            for (int i = 0; i < zorluklar.Length; i++) zorluklar[i] = Difficulty.Name(Difficulty.Levels[i]);
            kurZorluk = KurSecimKur(k, zorluklar, i => setupDifficulty = Difficulty.Levels[i], false, 0);
            kurZorlukYazi = U.Yazi(k, "", "kurulum-aciklama");

            U.Kalin(k, Dil.L("OYUN TÜRÜ"), "masa-etiket", "kurulum-alan");
            // evrak: iki sütun (üç sütunda uzun adlar, ör. "Günlük meydan okuma", üç satıra taşıp üst üste biniyordu); satır boyu ve
            // yazı boyu yazıya göre (UiKurulumEvrak.cs > KsEvrakKaroSigdir)
            kurTur = KurSecimKur(k, Senaryo.Adlar, i => setupSenaryo = i, true, ksEvrak ? 2 : 3);
            kurTurYazi = U.Yazi(k, "", "kurulum-aciklama", "uzun");

            U.Kalin(k, Dil.L("OLAY ANLATICISI"), "masa-etiket", "kurulum-alan");
            kurAnlatici = KurSecimKur(k, Anlatici.Adlar, i => setupAnlatici = i, false, 0);
            kurAnlaticiYazi = U.Yazi(k, "", "kurulum-aciklama", "uzun");
        }

        // ------------------------------------------------------------------ geliştirici: otomatik test

        VisualElement TestPenceresiKur(VisualElement ust)
        {
            ScrollView govde;
            var perde = ksEvrak
                ? KsEvrakTestKur(ust, () => testBolumuAcik = false, out govde)   // u395: evrak görünümünde test de kâğıt (UiKurulumEvrak.cs)
                : KurPencere(ust, Dil.L("Geliştirici: otomatik test"), Dil.L("Bot oynar, rapor yazar"), () => testBolumuAcik = false, out govde);
            // u275: toon'da seçimler, onay kutuları ve başlat düğmesi USS'ten (form kâğıdı görünümü; KurulumToon.uss)
            ky = new Yazici(this, govde.contentContainer) { SinifliSecim = ksToon || ksEvrak, SinifliVurgu = ksToon || ksEvrak };
            return perde;
        }

        /// <summary>Test penceresinin içeriği (pencere açıkken her kare; testBolumuAcik pencerenin açık olduğunu söyler).</summary>
        void TestBolumu(Yazici y)
        {
            y.Kucuk(Dil.L("Bot yeni bir oyunu yüksek hızda oynar: kartları cevaplar, kurye alır, dükkanla anlaşır, borcu öder. ") +
                    Dil.L("Olan her şeyi dosyaya yazar, sonunda pencerelerin ekran görüntülerini alır ve rapor klasörünü açar. ") +
                    Dil.L("Kayıtlarına dokunmaz (test boyunca kayıt kapalı). Bitince oradaki .zip dosyasını gönder."));
            y.Bolum(Dil.L("Süre"));
            var gunler = new string[TestModu.GunSecenekleri.Length];
            for (int i = 0; i < gunler.Length; i++) gunler[i] = TestModu.GunSecenekleri[i] switch { 180 => Dil.L("6 ay"), 365 => Dil.L("1 yıl"), int g => Dil.F("{0} gün", g) };
            y.Secim(gunler, Array.IndexOf(TestModu.GunSecenekleri, TestModu.HedefGun), i => TestModu.HedefGun = TestModu.GunSecenekleri[i]);
            y.Bolum(Dil.L("Hız"));
            var hizlar = new string[TestModu.HizSecenekleri.Length];
            int hi = -1;
            for (int i = 0; i < hizlar.Length; i++)
            {
                hizlar[i] = $"{TestModu.HizSecenekleri[i]:0}×";
                if (Mathf.Approximately(TestModu.Hiz, TestModu.HizSecenekleri[i])) hi = i;
            }
            y.Secim(hizlar, hi, i => TestModu.Hiz = TestModu.HizSecenekleri[i]);
            y.Bolum(Dil.L("Bot"));
            var turler = (TestModu.BotTuru[])Enum.GetValues(typeof(TestModu.BotTuru));
            var turAdlari = new string[turler.Length];
            for (int i = 0; i < turler.Length; i++) turAdlari[i] = TestModu.TurAdi(turler[i]);
            y.Secim(turAdlari, Array.IndexOf(turler, TestModu.Tur), i => TestModu.Tur = turler[i]);
            if (TestModu.Tur == TestModu.BotTuru.Akilli)
                y.Kucuk(Dil.L("Akıllı bot kartları okuyup maliyetine ve duruma göre seçer; iptal saatlerine uygun kurye, kârlı dükkan, ") +
                        Dil.L("ihtiyaca göre geliştirme, ekipman teklifi, pazarlık, fiyat ve kendi marketi kullanır. Her kararın nedeni dosyaya yazılır."));
            // Gece saatleri hızlı geçtiği için gün biraz daha kısa sürer
            float dkGun = GameClock.I != null ? GameClock.I.minutesPerSecond : 2f;
            float tahminDk = 1440f / (dkGun * TestModu.Hiz) * 0.85f * TestModu.HedefGun / 60f;
            y.Kucuk(Dil.F("Zorluk: kurulum ekranındaki seçim ({0}). Tahmini süre: ~{1:0} dakika ", Difficulty.Name(setupDifficulty), Mathf.Max(1f, tahminDk)) +
                    Dil.L("(bilgisayar yavaşsa daha uzun). Test sürerken Unity açık kalsın, bilgisayar uyumasın."));
            y.Onay(Dil.L("Faturalar ve sıfırdan başlangıç dahil (Klasik oyun türünde)"), TestModu.FaturaDahil, v => TestModu.FaturaDahil = v);
            if (TestModu.FaturaDahil)
            {
                y.Kucuk(Dil.L("Bot faturaları öder, sıkışınca tefeciye gider. Batınca test durmaz: iflas anı rapora yazılır, açık faturalar silinir ve ") +
                        Dil.L("oyun sürer. Tecrübe puanın ve rozetlerin kullanılmaz ve değişmez."));
                y.Onay(Dil.L("Kuruluş borcu bitmiş başla (geç oyunu ölçmek için)"), TestModu.BorcBitmis, v => TestModu.BorcBitmis = v);
                if (TestModu.BorcBitmis)
                    y.Kucuk(Dil.L("6 kuruluş faturası gelmez: ilk günden haftalık işletme faturası, aylık vergi, büyük hedefler ve 365. gün zaferi. ") +
                            Dil.L("Sıfırdan başlangıç (cep harçlığı, kurucu kurye) aynı."));
            }
            y.Dugme(Dil.L("Otomatik testi başlat"), () => deferred = () =>
            {
                Difficulty.Level = setupDifficulty;
                KurulumProfilEsitle();   // renkler ve arma kurulum ekranındaki seçim
                CompanyProfile.Name = Dil.L("Test Kurye");
                CompanyProfile.Degisti();
                TestModu.Baslat();
            }, true, "vurgu");
        }

        /// <summary>u167: kaydın oyun içi tarihi o anki dilde (kayıtta dakika varsa ondan; eski kayıtta yazılan metin).</summary>
        static string KayitTarihi(SaveData sd) => sd.totalMinutes > 0f ? GameClock.DateTextOf(sd.totalMinutes) : sd.gameDate;
    }
}
