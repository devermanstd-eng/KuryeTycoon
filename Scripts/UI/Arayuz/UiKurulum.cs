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
    ///  • Ortada iki kutu: "Şirketin" (önizleme, ad, ana ve ikincil renk; "+" özel renk kaydırıcılarını açar) ve "Oyun"
    ///    (zorluk, oyun türü karoları, olay anlatıcısı; her birinin altında seçili olanın açıklaması).
    ///  • Altta sabit şerit: yeni oyunun kayıt yuvası (üstüne yazma uyarısı) ve "Şirketi Kur ve Başla".
    /// "Nasıl oynanır?" ve geliştirici testi ekranın üstünde açılan pencerelerdir; rozet panosu da (UiRozetPanosu.cs) burada açılır.
    /// Ekranın vurgu rengi seçilmekte olan şirket rengidir (primary / secondary), UITheme.Accent değil: renk seçildikçe değişir.
    /// Ağaç bir kez kurulur (KurulumKokKur), değerler her kare yerinde güncellenir (KurulumYaz): yazı alanı odağını, düğmeler
    /// üstüne gelme durumunu kaybetmez. Kayıt listesi yalnız imzası değişince yeniden kurulur; test penceresi Yazici ile yazılır.
    /// Ayrı bir UIDocument: oyunun asıl arayüzü (UiKok.UiKur) oyun başlayınca kurulur, bu ekran o zaman kaldırılır;
    /// Esc menüsünden ana menüye dönülünce yeniden kurulur. Görünüm Kurye.uss'te ("kurulum-" sınıfları, u90 bölümü).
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
        Yazici ky;                   // yalnız geliştirici testi penceresinin içeriği
        int setupSenaryo;            // oyun türü (Senaryo.Tur)
        bool iflasAyarYuklendi, iflasEkranAyarlandi;   // u133
        int setupAnlatici = 1;       // olay anlatıcısı (Anlatici.Tur), varsayılan Klasik

        readonly List<KurVurgu> kurVurgular = new List<KurVurgu>();
        readonly List<VisualElement> kurSeritler = new List<VisualElement>();
        readonly VisualElement[] kurulumRenkler = new VisualElement[Presets.Length * 2];   // önce ana, sonra ikincil rengin kutuları
        readonly VisualElement[] kurOzelRenk = new VisualElement[2];
        readonly Slider[] kurKanal = new Slider[3];
        readonly Label[] kurKanalDeger = new Label[3];
        VisualElement kurKayitKap, kurOzel, kurNasilPerde, kurTestPerde;
        Label kurHikaye, kurHata, kurOzelBaslik, kurZorlukYazi, kurTurYazi, kurAnlaticiYazi, kurYuvaUyari, kurBaslaAlt;
        KurSecim kurZorluk, kurTur, kurAnlatici, kurYuva;
        string kurKayitImza;
        bool kurOzelAcik, kurNasilAcik;
        VisualElement onizZemin, onizLogoDis, onizLogoIc, onizKurye, onizKuryeIc;
        Label onizHarf, onizAd, onizAlt;

        static readonly string[] NasilMaddeleri =
        {
            "Dükkanlarla anlaş, kurye al, siparişleri zamanında teslim ettir. Hızlı teslimat puanını ve pazar payını büyütür.",
            "Gelirin: dükkan komisyonu ve teslimat ücreti. Giderin: kurye hakedişi, ekipman, geliştirmeler, personel.",
            "Kuryeler serbest çalışır: saatte iyi kazanırsa mutlu olur, uzun günler biriktikçe yorulur. Çok kurye alırsan iş başına düşen kazanç azalır.",
            "İtibar son iki haftanın müşteri puanıdır; iptal edilen sipariş 1 yıldız sayılır.",
            "Büyüdükçe hızlanırsın: büyük kilometre taşları geliri kalıcı artırır, Operasyon otomasyonu günlük işleri devralır ve oyun kapalıyken de kazandırır. " +
            "Şirket değerlenince satıp daha büyük bir şehirde marka puanlarıyla yeniden başlayabilirsin.",
            "Şehir yaşıyor: gündüz ve gece, hava, trafik ve şehir olayları siparişleri ve kuryeleri etkiler.",
            "İlk hedef: banka kredisini zamanında ödemek. Sonrası: şehrin en büyük kurye şirketi olmak.",
        };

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
            if (kurulumKok != null && kurulumV2 != HudV2)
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
                setupDifficulty = (DifficultyLevel)IflasAkisi.Zorluk;
                setupDifficultyLoaded = true;
                setupSenaryo = IflasAkisi.Senaryo_;
                setupAnlatici = IflasAkisi.Anlatici_;
                if (IflasAkisi.Yuva >= 0) newGameSlot = IflasAkisi.Yuva;
            }
            if (kurulumKok == null && !KurulumKokKur()) return;   // panel bir sonraki karede hazır olur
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
            root.EnableInClassList("hud-v2", kurulumV2);
            var font = UITheme.UIFont;
            if (font != null) root.style.unityFontDefinition = new StyleFontDefinition(FontDefinition.FromFont(font));

            kurVurgular.Clear();
            kurSeritler.Clear();
            kurKayitImza = null;
            var kok = U.El(root, "kurulum-zemin");
            kurSeritler.Add(U.Gecirgen(kok, "kurulum-serit"));

            // Üst: başlık ve hikâye
            var ust = U.El(kok, "kurulum-ust");
            // u97: yeni şirket ekranına kayıtlar ekranından gelinir; geri dönüş (Esc de döner: GameUI.OnGUI)
            U.Dugme(ust, "← Kayıtlar", () => AnaEkranaGec(AnaEkran.Kayitlar), "anamenu-geri");
            var basliklar = U.Gecirgen(ust, "kurulum-ust-yazilar");
            U.Kalin(basliklar, "KURYE TYCOON · YENİ OYUN", "masa-etiket", "kurulum-ust-etiket");
            U.Kalin(basliklar, "Kurye Şirketini Kur", "kurulum-baslik");
            kurHikaye = U.Yazi(basliklar, "", "kurulum-hikaye");
            bool gelistirici = Application.isEditor || Debug.isDebugBuild;
            if (gelistirici) U.Dugme(ust, "Geliştirici testi", () => testBolumuAcik = true, "kucuk-dg", "kurulum-gelistirici");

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
            U.Kalin(yuva, "YENİ OYUNUN KAYIT YUVASI", "masa-etiket");
            var yuvalar = new string[SaveSystem.SlotCount];
            for (int i = 0; i < yuvalar.Length; i++) yuvalar[i] = $"{i + 1}. yuva";
            kurYuva = KurSecimKur(yuva, yuvalar, i => newGameSlot = i, false, 0);
            kurYuvaUyari = U.Yazi(altIc, "", "kurulum-yuva-uyari");
            U.Gecirgen(altIc, "esnek");
            kurBaslaAlt = KurVurguDugme(altIc, "Şirketi Kur ve Başla", "", KurulumBasla, false, "kurulum-dg", "kurulum-basla").alt;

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
            kurNasilPerde = null;
            kurTestPerde = null;
            kurNasilAcik = false;
            testBolumuAcik = false;     // ana menüye dönünce test penceresi kendiliğinden açılmasın
            kurKayitImza = null;
            kurVurgular.Clear();
            kurSeritler.Clear();
            Array.Clear(kurulumRenkler, 0, kurulumRenkler.Length);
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
                        $"Yıllarca {FamilyLoan.EskiSirket}'te kuryelik yaptın. Banka kredi vermedi; cebindeki {Ft(gb.BaslangicKasasi(setupDifficulty))} ve " +
                        "kendi bisikletinle kendi kurye şirketini kuruyorsun. İlk paketleri sen taşıyacaksın. Her birkaç günde bir fatura gelecek ve " +
                        "her seferinde büyüyecek; batarsan faturalara ödediğin para tecrübe puanı olur, yeni şirketin daha güçlü başlar. " +
                        "Eski patronun artık rakiplerinden biri.");
            else
                U.Metin(kurHikaye,
                        $"Yıllarca {FamilyLoan.EskiSirket}'te kuryelik yaptın. Şimdi {FamilyLoan.Banka}'tan aldığın {Ft(borc)} girişimci kredisiyle kendi kurye " +
                        "şirketini kuruyorsun. " +
                        (borc > gb.BaslangicKasasi(setupDifficulty) ? $"Kuruluş masraflarından sonra kasada {Ft(gb.BaslangicKasasi(setupDifficulty))} kalıyor. " : "") +
                        $"Krediyi faiziyle ({Ft(toplamBorc)}) Temmuz sonuna kadar ayda ~{Ft(toplamBorc / 5)} taksitle geri ödemen gerekiyor; " +
                        "eski patronun artık rakiplerinden biri.");

            // Şirketin: renk kutuları, özel renk, önizleme
            for (int h = 0; h < 2; h++)
            {
                Color c = h == 0 ? primary : secondary;
                bool hazirRenk = false;
                for (int i = 0; i < Presets.Length; i++)
                {
                    bool sec = Benzer(Presets[i], c);
                    hazirRenk |= sec;
                    var kutu = kurulumRenkler[h * Presets.Length + i];
                    if (kutu != null) U.Sinif(kutu, "secili", sec);
                }
                var ozel = kurOzelRenk[h];
                U.Sinif(ozel, "secili", !hazirRenk);
                U.Sinif(ozel, "acik", kurOzelAcik && editingColor == h);
                if (hazirRenk) ZeminSil(ozel); else U.Zemin(ozel, c);
            }
            U.Goster(kurOzel, kurOzelAcik);
            if (kurOzelAcik)
            {
                Color c = editingColor == 0 ? primary : secondary;
                U.Metin(kurOzelBaslik, editingColor == 0 ? "ÖZEL RENK · ANA RENK" : "ÖZEL RENK · İKİNCİL RENK");
                for (int k = 0; k < 3; k++)
                {
                    float v = Mathf.Clamp01(k == 0 ? c.r : k == 1 ? c.g : c.b);
                    if (Mathf.Abs(kurKanal[k].value - v) > 1e-4f) kurKanal[k].SetValueWithoutNotify(v);
                    U.Metin(kurKanalDeger[k], Mathf.RoundToInt(v * 255f).ToString());
                }
            }
            OnizlemeYenile();

            // Oyun: zorluk, tür, anlatıcı
            KurSecimBoya(kurZorluk, Array.IndexOf(Difficulty.Levels, setupDifficulty));
            U.Metin(kurZorlukYazi, Difficulty.Description(setupDifficulty));
            KurSecimBoya(kurTur, setupSenaryo);
            string ek = setupSenaryo == (int)Senaryo.Tur.GunlukMeydan ? $" Bugünün şehri: #{Senaryo.BugununTohumu()}." : "";
            U.Metin(kurTurYazi, Senaryo.Aciklamalar[setupSenaryo] + ek);
            KurSecimBoya(kurAnlatici, setupAnlatici);
            U.Metin(kurAnlaticiYazi, Anlatici.Aciklamalar[setupAnlatici] + " Oyun sırasında Ayarlar'dan değiştirilebilir.");

            // Alt şerit: kayıt yuvası
            for (int i = 0; i < kurYuva.ogeler.Count; i++)
                U.Metin(kurYuva.ogeler[i], $"{i + 1}. yuva" + (slotSaves[i] != null ? " (dolu)" : ""));
            KurSecimBoya(kurYuva, newGameSlot);
            bool ustuneYazar = newGameSlot >= 0 && slotSaves[newGameSlot] != null;
            U.Goster(kurYuvaUyari, ustuneYazar);
            if (ustuneYazar)
                U.Metin(kurYuvaUyari, $"{newGameSlot + 1}. yuvadaki \"{slotSaves[newGameSlot].companyName}\" kaydı, yeni oyun ilk kez kaydedilince silinir.");
            U.Metin(kurBaslaAlt, newGameSlot >= 0 ? $"{newGameSlot + 1}. yuvaya kaydedilir" : "");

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
            y.Baslik($"Marka · {v.puan} harcanabilir puan");
            y.Kucuk($"{v.satilan} şirket sattın" + (string.IsNullOrEmpty(v.sonSirket) ? "" : $" (son: {v.sonSirket})") +
                    $". Yeni Klasik oyunun {Marka.Sehirler[Marka.SiradakiSehir]} şehrinde kurulur: daha çok sipariş, daha güçlü rakipler. " +
                    $"Satılan her şirket komisyon gelirini kalıcı %5 artırır (şu an ×{Marka.GelirCarpani:0.00}).");
            var perkler = (MarkaPerk[])Enum.GetValues(typeof(MarkaPerk));
            foreach (var p in perkler)
            {
                int lv = v.seviye[(int)p], maks = Marka.PerkMaks[(int)p];
                y.KV($"{Marka.PerkAdlari[(int)p]} ({lv}/{maks})", Marka.PerkEtkisi(p, lv));
                if (lv < maks)
                {
                    int bedel = Marka.PerkBedeli(p);
                    var perk = p;
                    y.Dugme($"Yükselt: {Marka.PerkEtkisi(p, lv + 1)} — {bedel} puan", () => Marka.PerkAl(perk), v.puan >= bedel, "kucuk-dg");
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
            CompanyProfile.Name = string.IsNullOrEmpty(companyName.Trim()) ? "Swift Courier" : companyName.Trim();
            CompanyProfile.Primary = primary;
            CompanyProfile.Secondary = secondary;
            if (newGameSlot >= 0) SaveSystem.Slot = newGameSlot;
            deferred = () => YuklemePerdesi.Baslat(() => GameBootstrap.I.StartGame());   // u143: yükleme ekranı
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
            for (int i = 0; i < s.ogeler.Count; i++)
            {
                var l = s.ogeler[i];
                bool sec = i == secili;
                l.EnableInClassList("secili", sec);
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
            U.Dugme(bas, "Kapat", kapat, "kurulum-kapat");
            govde = KurKaydir(kart, "kurulum-pencere-govde");
            U.Goster(perde, false);
            return perde;
        }

        // ------------------------------------------------------------------ sol sütun: kayıtlı oyunlar, nasıl oynanır

        /// <summary>
        /// Kayıtlı oyunlar: her yuva bir kart (şirket renginde rozet, ad, gün ve kasa, kayıt zamanı), altında Devam et ve Sil.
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
            U.Kalin(kap, $"{t.puan} tecrübe", "kurulum-kayit-tecrube-yazi");
            U.Dugme(kap, "Rozetler", () =>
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
                  .Append(ColorUtility.ToHtmlStringRGB(sd.primary)).Append(ColorUtility.ToHtmlStringRGB(sd.secondary));
            }
            string imza = sb.ToString();
            if (imza == kurKayitImza) return;
            kurKayitImza = imza;

            kurKayitKap.Clear();
            kurVurgular.RemoveAll(v => v.kayit);
            U.Kalin(kurKayitKap, "KAYITLI OYUNLAR", "masa-etiket", "kurulum-liste-baslik");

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
                    U.Yazi(bos, $"{i + 1}. yuva", "kurulum-kayit-yuva");
                    U.Yazi(bos, "boş", "kurulum-kayit-bos-yazi");
                    if (confirmDeleteSlot == i)
                    {
                        // u98: kaydı olmayan ama tecrübesi kalan yuva: tecrübeyi de sil
                        U.Yazi(bos, "Bu yuvanın tecrübesi ve rozetleri silinsin mi?", "kurulum-kayit-soru");
                        U.Dugme(bos, "Evet, sıfırla", () =>
                        {
                            if (!MasaTikSerbest()) return;
                            deferred = () => { Tecrube.YuvayiSifirla(slot); confirmDeleteSlot = -1; kurKayitImza = null; };
                        }, "ilk", "tehlike");
                        U.Dugme(bos, "Vazgeç", () => confirmDeleteSlot = -1);
                        continue;
                    }
                    if (YuvaTecrubesi(bos, slot))   // u98: kaydı gitse de yuvanın tecrübesi kalır; istenirse sıfırlanır
                        U.Dugme(bos, "Sıfırla", () => { if (MasaTikSerbest()) confirmDeleteSlot = slot; }, "kucuk-dg", "kurulum-sil");
                    // u97: boş yuvada yeni şirket kur (yeni oyun bu yuvaya kaydedilir)
                    U.Dugme(bos, "+ Yeni oyun", () =>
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
                var rozet = U.Gecirgen(ustSira, "kurulum-kayit-rozet");
                U.Zemin(rozet, U.A(sd.primary, 1f));
                U.Renk(U.Kalin(rozet, BuyukHarf(ad.Substring(0, 1)), "kurulum-kayit-harf"), U.A(sd.secondary, 1f));
                var metin = U.Gecirgen(ustSira, "kurulum-kayit-metin");
                U.Kalin(metin, ad, "kurulum-kayit-ad");
                U.Yazi(metin, $"{sd.companyDay}. gün ({sd.gameDate}) · kasa {(sd.economy != null ? Ft(sd.economy.money) : "?")}", "kurulum-kayit-alt");
                U.Yazi(metin, $"{i + 1}. yuva · kaydedildi: {sd.savedAt}", "kurulum-kayit-alt", "minik");
                if (eski) U.Cip(ustSira, "ESKİ SÜRÜM", U.Uyari);
                YuvaTecrubesi(ustSira, slot);   // u98

                var dugmeler = U.Gecirgen(kart, "kurulum-kayit-dugmeler");
                if (confirmDeleteSlot == i)
                {
                    var tv = Tecrube.Oku(slot);
                    U.Yazi(dugmeler, tv != null && (tv.puan > 0 || tv.toplamPuan > 0)
                        ? $"Kayıt ve bu yuvanın tecrübesi ({tv.puan} puan, rozetler) silinsin mi?" : "Bu kayıt silinsin mi?", "kurulum-kayit-soru");
                    U.Dugme(dugmeler, "Evet, sil", () =>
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
                    U.Dugme(dugmeler, "Vazgeç", () => confirmDeleteSlot = -1);
                }
                else
                {
                    bool sor = eski && confirmOldSlot != slot;
                    string devamYazi = sor || !eski ? "Yükle" : "Yine de aç";
                    Action devam = () =>
                    {
                        if (!MasaTikSerbest()) return;   // eski kayıtta "Devam et"in çift tıkı "Yine de aç" sayılmasın
                        if (sor) { confirmOldSlot = slot; return; }
                        deferred = () => YuklemePerdesi.Baslat(() =>   // u143: yükleme ekranı
                        {
                            confirmOldSlot = -1;
                            SaveSystem.Slot = slot;
                            if (!GameBootstrap.I.LoadGame()) setupSaveChecked = false;
                        });
                    };
                    if (i == enYeni) KurVurguDugme(dugmeler, devamYazi, null, devam, true, "kurulum-dg", "kurulum-devam");
                    else U.Dugme(dugmeler, devamYazi, devam, "ilk", "kurulum-devam");
                    U.Dugme(dugmeler, "Sil", () => { if (MasaTikSerbest()) confirmDeleteSlot = slot; }, "kurulum-sil");
                }
                if (confirmOldSlot == i)
                    U.Yazi(kart, "Bu kayıt oyunun eski bir sürümünden: o zamandan beri şehir planı ve bazı kurallar değişti. Açılır ama dükkanlar ve kuryeler " +
                                 "yanlış yerde çıkabilir, denge tutmayabilir. Yeni oyun önerilir; yine de açmak için \"Yine de aç\"a bas.",
                           "kurulum-kayit-uyari");
            }
        }

        void NasilKutusuKur(VisualElement ust)
        {
            var k = U.El(ust, "kurulum-kutu");
            U.Kalin(k, "İLK KEZ Mİ OYNUYORSUN?", "masa-etiket");
            U.Yazi(k, "Dükkanlarla anlaş, kurye al, siparişleri zamanında teslim ettir. Gerisi kısa rehberde.", "kurulum-not");
            U.Dugme(k, "Nasıl oynanır?", () => kurNasilAcik = true, "kurulum-tam");
        }

        VisualElement NasilPenceresiKur(VisualElement ust)
        {
            var perde = KurPencere(ust, "Bu oyunda ne yapacaksın?", "Kısa rehber", () => kurNasilAcik = false, out var govde);
            foreach (var m in NasilMaddeleri)
            {
                var s = U.Gecirgen(govde, "kurulum-madde");
                U.Gecirgen(s, "kurulum-madde-nokta");
                U.Yazi(s, m, "kurulum-madde-yazi");
            }
            U.Yazi(govde, "Boşluk: duraklat · 1–8: hız · H: sipariş yoğunluğu · F10: fotoğraf modu · Esc: menü. Oyun her gece kendini kaydeder.",
                   "kurulum-kisayol");
            return perde;
        }

        // ------------------------------------------------------------------ "Şirketin": ad, renkler, önizleme

        void SirketKutusuKur(VisualElement ust)
        {
            var k = U.El(ust, "kurulum-kutu", "kurulum-sutun");
            U.Kalin(k, "Şirketin", "kurulum-kutu-baslik");
            k.Add(OnizlemeKur());

            U.Kalin(k, "ŞİRKET ADI", "masa-etiket", "kurulum-alan");
            // Bir kez kurulur: yazarken odak kaybolmaz
            var ad = new TextField { maxLength = 24, value = companyName };
            ad.AddToClassList("kurulum-ad");
            ad.RegisterValueChangedCallback(e => companyName = e.newValue);
            k.Add(ad);

            RenkSatiriKur(k, 0, "ANA RENK");
            RenkSatiriKur(k, 1, "İKİNCİL RENK");

            // Özel renk: "+" kutusuyla açılır, hangi satırdan açıldıysa o rengi ayarlar
            kurOzel = U.El(k, "kurulum-ozel");
            kurOzelBaslik = U.Kalin(kurOzel, "", "masa-etiket");
            string[] kanallar = { "Kırmızı", "Yeşil", "Mavi" };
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

        /// <summary>Bir rengin satırı: 10 hazır renk ve sonda "+" (özel renk). hangi: 0 ana, 1 ikincil.</summary>
        void RenkSatiriKur(VisualElement ust, int hangi, string ad)
        {
            U.Kalin(ust, ad, "masa-etiket", "kurulum-alan");
            var sira = U.El(ust, "kurulum-renkler");
            for (int i = 0; i < Presets.Length; i++)
            {
                var renk = Presets[i];
                var kutu = U.El(sira, "kurulum-renk");
                U.Zemin(kutu, renk);
                U.Tikla(kutu, () => { editingColor = hangi; RenkSec(renk); });
                kurulumRenkler[hangi * Presets.Length + i] = kutu;
            }
            var ozel = U.El(sira, "kurulum-renk", "ozel");
            U.Kalin(ozel, "+", "kurulum-renk-arti");
            U.Tikla(ozel, () =>
            {
                if (!MasaTikSerbest()) return;   // çift tık açıp hemen kapatmasın
                if (kurOzelAcik && editingColor == hangi) kurOzelAcik = false;
                else { kurOzelAcik = true; editingColor = hangi; }
            });
            kurOzelRenk[hangi] = ozel;
        }

        static bool Benzer(Color a, Color b) => Mathf.Abs(a.r - b.r) + Mathf.Abs(a.g - b.g) + Mathf.Abs(a.b - b.b) < 0.02f;

        void RenkSec(Color p)
        {
            p.a = 1f;
            if (editingColor == 0) primary = p; else secondary = p;
        }

        void RenkKanali(int kanal, float v)
        {
            Color c = editingColor == 0 ? primary : secondary;
            if (kanal == 0) c.r = v; else if (kanal == 1) c.g = v; else c.b = v;
            RenkSec(c);
        }

        VisualElement OnizlemeKur()
        {
            onizZemin = U.El(null, "kurulum-onizleme");
            onizLogoDis = U.El(onizZemin, "kurulum-logo");
            onizLogoIc = U.El(onizLogoDis, "kurulum-logo-ic");
            onizHarf = U.Kalin(onizLogoIc, "K", "kurulum-harf");
            var metin = U.El(onizZemin, "kurulum-oniz-metin");
            onizAd = U.Kalin(metin, "", "kurulum-oniz-ad");
            onizAlt = U.Yazi(metin, "Kurye montu, çanta ve araçlar bu renklerde olacak", "kurulum-oniz-alt");
            onizKurye = U.El(onizZemin, "kurulum-kurye");
            onizKuryeIc = U.El(onizKurye, "kurulum-kurye-ic");
            return onizZemin;
        }

        void OnizlemeYenile()
        {
            if (onizZemin == null) return;
            U.Zemin(onizZemin, primary);
            U.Zemin(onizLogoDis, secondary);
            U.Zemin(onizLogoIc, primary);
            U.Zemin(onizKurye, secondary);
            U.Zemin(onizKuryeIc, primary);
            string ad = companyName.Trim();
            U.Metin(onizHarf, string.IsNullOrEmpty(ad) ? "K" : ad.Substring(0, 1).ToUpper());
            U.Metin(onizAd, ad);
            U.Renk(onizHarf, secondary);
            U.Renk(onizAd, secondary);
            U.Renk(onizAlt, secondary);
        }

        // ------------------------------------------------------------------ "Oyun": zorluk, oyun türü, anlatıcı

        void OyunKutusuKur(VisualElement ust)
        {
            var k = U.El(ust, "kurulum-kutu", "kurulum-sutun", "ikinci");
            U.Kalin(k, "Oyun", "kurulum-kutu-baslik");

            U.Kalin(k, "ZORLUK", "masa-etiket", "kurulum-alan", "ilk");
            var zorluklar = new string[Difficulty.Levels.Length];
            for (int i = 0; i < zorluklar.Length; i++) zorluklar[i] = Difficulty.Name(Difficulty.Levels[i]);
            kurZorluk = KurSecimKur(k, zorluklar, i => setupDifficulty = Difficulty.Levels[i], false, 0);
            kurZorlukYazi = U.Yazi(k, "", "kurulum-aciklama");

            U.Kalin(k, "OYUN TÜRÜ", "masa-etiket", "kurulum-alan");
            kurTur = KurSecimKur(k, Senaryo.Adlar, i => setupSenaryo = i, true, 3);
            kurTurYazi = U.Yazi(k, "", "kurulum-aciklama", "uzun");

            U.Kalin(k, "OLAY ANLATICISI", "masa-etiket", "kurulum-alan");
            kurAnlatici = KurSecimKur(k, Anlatici.Adlar, i => setupAnlatici = i, false, 0);
            kurAnlaticiYazi = U.Yazi(k, "", "kurulum-aciklama", "uzun");
        }

        // ------------------------------------------------------------------ geliştirici: otomatik test

        VisualElement TestPenceresiKur(VisualElement ust)
        {
            var perde = KurPencere(ust, "Geliştirici: otomatik test", "Bot oynar, rapor yazar", () => testBolumuAcik = false, out var govde);
            ky = new Yazici(this, govde.contentContainer);
            return perde;
        }

        /// <summary>Test penceresinin içeriği (pencere açıkken her kare; testBolumuAcik pencerenin açık olduğunu söyler).</summary>
        void TestBolumu(Yazici y)
        {
            y.Kucuk("Bot yeni bir oyunu yüksek hızda oynar: kartları cevaplar, kurye alır, dükkanla anlaşır, borcu öder. " +
                    "Olan her şeyi dosyaya yazar, sonunda pencerelerin ekran görüntülerini alır ve rapor klasörünü açar. " +
                    "Kayıtlarına dokunmaz (test boyunca kayıt kapalı). Bitince oradaki .zip dosyasını gönder.");
            y.Bolum("Süre");
            var gunler = new string[TestModu.GunSecenekleri.Length];
            for (int i = 0; i < gunler.Length; i++) gunler[i] = TestModu.GunSecenekleri[i] switch { 180 => "6 ay", 365 => "1 yıl", int g => $"{g} gün" };
            y.Secim(gunler, Array.IndexOf(TestModu.GunSecenekleri, TestModu.HedefGun), i => TestModu.HedefGun = TestModu.GunSecenekleri[i]);
            y.Bolum("Hız");
            var hizlar = new string[TestModu.HizSecenekleri.Length];
            int hi = -1;
            for (int i = 0; i < hizlar.Length; i++)
            {
                hizlar[i] = $"{TestModu.HizSecenekleri[i]:0}×";
                if (Mathf.Approximately(TestModu.Hiz, TestModu.HizSecenekleri[i])) hi = i;
            }
            y.Secim(hizlar, hi, i => TestModu.Hiz = TestModu.HizSecenekleri[i]);
            y.Bolum("Bot");
            var turler = (TestModu.BotTuru[])Enum.GetValues(typeof(TestModu.BotTuru));
            var turAdlari = new string[turler.Length];
            for (int i = 0; i < turler.Length; i++) turAdlari[i] = TestModu.TurAdi(turler[i]);
            y.Secim(turAdlari, Array.IndexOf(turler, TestModu.Tur), i => TestModu.Tur = turler[i]);
            if (TestModu.Tur == TestModu.BotTuru.Akilli)
                y.Kucuk("Akıllı bot kartları okuyup maliyetine ve duruma göre seçer; iptal saatlerine uygun kurye, kârlı dükkan, " +
                        "ihtiyaca göre geliştirme, ekipman teklifi, pazarlık, fiyat ve kendi marketi kullanır. Her kararın nedeni dosyaya yazılır.");
            // Gece saatleri hızlı geçtiği için gün biraz daha kısa sürer
            float dkGun = GameClock.I != null ? GameClock.I.minutesPerSecond : 2f;
            float tahminDk = 1440f / (dkGun * TestModu.Hiz) * 0.85f * TestModu.HedefGun / 60f;
            y.Kucuk($"Zorluk: kurulum ekranındaki seçim ({Difficulty.Name(setupDifficulty)}). Tahmini süre: ~{Mathf.Max(1f, tahminDk):0} dakika " +
                    "(bilgisayar yavaşsa daha uzun). Test sürerken Unity açık kalsın, bilgisayar uyumasın.");
            y.Onay("Faturalar ve sıfırdan başlangıç dahil (Klasik oyun türünde)", TestModu.FaturaDahil, v => TestModu.FaturaDahil = v);
            if (TestModu.FaturaDahil)
            {
                y.Kucuk("Bot faturaları öder, sıkışınca tefeciye gider. Batınca test durmaz: iflas anı rapora yazılır, açık faturalar silinir ve " +
                        "oyun sürer. Tecrübe puanın ve rozetlerin kullanılmaz ve değişmez.");
                y.Onay("Kuruluş borcu bitmiş başla (geç oyunu ölçmek için)", TestModu.BorcBitmis, v => TestModu.BorcBitmis = v);
                if (TestModu.BorcBitmis)
                    y.Kucuk("6 kuruluş faturası gelmez: ilk günden haftalık işletme faturası, aylık vergi, büyük hedefler ve 365. gün zaferi. " +
                            "Sıfırdan başlangıç (cep harçlığı, kurucu kurye) aynı.");
            }
            y.Dugme("Otomatik testi başlat", () => deferred = () =>
            {
                Difficulty.Level = setupDifficulty;
                CompanyProfile.Name = "Test Kurye";
                CompanyProfile.Primary = primary;
                CompanyProfile.Secondary = secondary;
                TestModu.Baslat();
            }, true, "vurgu");
        }
    }
}
