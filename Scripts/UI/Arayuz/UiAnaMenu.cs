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

        void AnaMenuKur(VisualElement root)
        {
            // 1) Ana menü
            amMenu = U.El(root, "kurulum-zemin", "anamenu-zemin");
            // u192: giriş ekranı görselleri (yoksa eski düz görünüm) ve stili (AnaMenu.uss; Kurye.uss'e ek, yalnız bu ekranda)
            var amStil = AnaMenuGorselleri.Stil;
            if (amStil != null) amMenu.styleSheets.Add(amStil);
            var arkaDoku = AnaMenuGorselleri.Arka;
            var logoDoku = AnaMenuGorselleri.Logo;
            amMenu.EnableInClassList("am-gorsel", arkaDoku != null);
            amMenu.EnableInClassList("am-duz", arkaDoku == null);
            amArka = null;
            if (arkaDoku != null)
            {
                amArka = U.Gecirgen(amMenu, "am-arka");
                amArka.style.backgroundImage = new StyleBackground(arkaDoku);
                U.Gecirgen(amMenu, "am-karart");
            }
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
            var liste = U.El(panel, "anamenu-liste");
            amDevam = KurVurguDugme(liste, Dil.L("Devam et"), "", AnaMenuDevam, false, "kurulum-dg", "anamenu-dg", "anamenu-devam");
            U.Dugme(liste, Dil.L("Kayıtlar / Yeni oyun"), () => { if (MasaTikSerbest()) AnaEkranaGec(AnaEkran.Kayitlar); }, "anamenu-dg");
            amTecrube = U.Dugme(liste, Dil.L("Tecrübe"), () =>
            {
                if (!MasaTikSerbest()) return;
                panoAcik = true;
                panoSifirlaOnay = false;
            }, "anamenu-dg");
            // u189: ödül duvarı (Ustalık albümü; en son oynanan yuvanınki, tecrübe düğmesi gibi)
            amOdul = U.Dugme(liste, Dil.L("Ödül duvarı"), () => { if (MasaTikSerbest()) OdulDuvariAc(); }, "anamenu-dg");
            U.Dugme(liste, Dil.L("Ayarlar"), () => { if (MasaTikSerbest()) AnaEkranaGec(AnaEkran.Ayarlar); }, "anamenu-dg");
            U.Dugme(liste, Dil.L("Çıkış"), () => { if (MasaTikSerbest()) OyundanCik(); }, "anamenu-dg", "anamenu-cikis");
            // u142: oyuncu menüdeyken şehir kurulumunun bir kısmı önceden: bina tasarımları karede ~3 ms okunur, çevre
            // modellerinin hesabı arka planda (AtolyeUretici.OnIsitAdim). "Devam et" ya da yeni oyunda açılış o kadar kısalır.
            bool onIsitBitti = false;
            amMenu.schedule.Execute(() => { if (!onIsitBitti) onIsitBitti = AtolyeUretici.OnIsitAdim(3.0); })
                  .StartingIn(300).Every(0).Until(() => onIsitBitti);
            // u146: ilk açılışta (önbellek boş) bina modelleri menüdeyken hazırlanır: ilerleme menünün altında
            var isitYazi = U.Yazi(orta, "", "anamenu-isitma");
            amMenu.schedule.Execute(() =>
            {
                bool sur = AtolyeUretici.IsitmaSuruyor && AtolyeUretici.IsitmaHesaplanan > 0;
                U.Metin(isitYazi, sur ? Dil.F("İlk açılış: şehir modelleri hazırlanıyor… %{0:0} (beklemeden de başlayabilirsin)", AtolyeUretici.IsitmaIlerleme * 100f) : "");
            }).StartingIn(500).Every(250);
            // u192: ipucu kartı (6 sn'de bir sıradaki; tıklayınca hemen, fare üstündeyken durur)
            amIpucu = U.El(orta, "am-ipucu");
            var ipBas = U.Gecirgen(amIpucu, "am-ipucu-bas");
            U.Kalin(ipBas, Dil.L("İpucu"), "am-ipucu-etiket");
            amIpucuNo = U.Yazi(ipBas, "", "am-ipucu-no");
            amIpucuYazi = U.Yazi(amIpucu, "", "am-ipucu-yazi");
            amIpucuUst = false;
            amIpucu.RegisterCallback<PointerEnterEvent>(_ => amIpucuUst = true);
            amIpucu.RegisterCallback<PointerLeaveEvent>(_ => amIpucuUst = false);
            amIpucu.RegisterCallback<ClickEvent>(e => { e.StopPropagation(); AmIpucuGec(); });
            amIpucuSira = Random.Range(0, AmIpuclari.Length);
            AmIpucuYaz();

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

            amMenu.RegisterCallback<GeometryChangedEvent>(_ => AmBoyutla());
            amMenu.schedule.Execute(AnaMenuCanlandir).Every(33);

            // 2) Kayıtlar
            amKayit = U.El(root, "kurulum-zemin", "anamenu-ekran");
            kurSeritler.Add(U.Gecirgen(amKayit, "kurulum-serit"));
            EkranUstKur(amKayit, Dil.L("ORDER PLEASE · KAYITLAR"), Dil.L("Kayıtlı oyunlar"),
                        Dil.L("Bir kaydı yükle ya da boş bir yuvada yeni şirket kur. Oyun her gece kendini o yuvaya kaydeder."));
            var kayitGovde = KurKaydir(amKayit, "anamenu-govde");
            amKayitHata = U.Yazi(kayitGovde, "", "kurulum-hata");
            kurKayitKap = U.El(kayitGovde, "kurulum-kayitlar", "anamenu-kayitlar");
            kurKayitImza = null;   // liste yeni kapta yeniden kurulsun

            // 3) Ayarlar
            amAyar = U.El(root, "kurulum-zemin", "anamenu-ekran");
            kurSeritler.Add(U.Gecirgen(amAyar, "kurulum-serit"));
            EkranUstKur(amAyar, Dil.L("ORDER PLEASE · AYARLAR"), Dil.L("Ayarlar"),
                        Dil.L("Bu bilgisayarda kalıcı. Oyun sırasında Esc > Ayarlar'da daha fazla ayar var."));
            var ayarGovde = KurKaydir(amAyar, "anamenu-govde");
            var kart = U.El(ayarGovde, "kurulum-kutu", "anamenu-ayar-kart");
            ay = new Yazici(this, kart);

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

        void AnaMenuYaz()
        {
            if (amMenu == null) return;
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
                U.Goster(amDevam.d, slot >= 0);
                if (slot >= 0)
                {
                    var sd = slotSaves[slot];
                    string ad = string.IsNullOrEmpty(sd.companyName) ? "?" : sd.companyName;
                    U.Metin(amDevam.alt, Dil.F("{0} · {1}. gün · {2}. yuva", ad, sd.companyDay, slot + 1) + (SaveSystem.IsOld(sd) ? Dil.L(" · eski sürüm") : ""));
                }
                // u98: tecrübe yuvaya bağlı; ana menüdeki düğme en son oynanan yuvanınkini açar (her yuvanınki Kayıtlar'da)
                int ty = slot >= 0 ? slot : SaveSystem.Slot;
                if (!panoAcik && !odulDuvariAcik) Tecrube.YuvayaGec(ty);
                long puan = Tecrube.Veri.puan;
                U.Metin(amTecrube, puan > 0 ? Dil.F("Tecrübe ({0} puan · {1}. yuva)", puan, Tecrube.Yuva + 1) : Dil.F("Tecrübe ({0}. yuva)", Tecrube.Yuva + 1));
                if (amOdul != null) U.Metin(amOdul, OdulDuvariDugmeYazisi());
                SonOyunYaz(slot);
            }
            else if (anaEkran == AnaEkran.Ayarlar && ay != null)
            {
                ay.Basla();
                AyarlarIcerik(ay);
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
            U.Metin(amSonAlt, Dil.F("{0}. gün ({1}) · kasa {2}", sd.companyDay, KayitTarihi(sd), (sd.economy != null ? Ft(sd.economy.money) : "?")));
            U.Zemin(amSonSerit, sd.primary.a > 0.01f ? sd.primary : new Color(1f, 0.77f, 0.25f));
        }

        /// <summary>"2026-12-10 u191 (açıklama)" → "2026-12-10 u191".</summary>
        static string KisaSurum(string surum)
        {
            if (string.IsNullOrEmpty(surum)) return "";
            int p = surum.IndexOf(" (", System.StringComparison.Ordinal);
            return p > 0 ? surum.Substring(0, p) : surum;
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
            if (amLogoKap != null)
            {
                var doku = AnaMenuGorselleri.Logo;
                float oran = doku != null && doku.height > 0 ? (float)doku.width / doku.height : 2.2f;
                float lh = Mathf.Clamp(h - 580f, 96f, 250f);
                float lw = Mathf.Min(lh * oran, w * 0.9f);
                lh = lw / oran;
                if (Mathf.Abs(amLogoKap.resolvedStyle.height - lh) > 1f || Mathf.Abs(amLogoKap.resolvedStyle.width - lw) > 1f)
                {
                    amLogoKap.style.width = lw;
                    amLogoKap.style.height = lh;
                }
            }
            amSonDar = w < 1080f;   // ortadaki panelle çakışmasın (görünürlük SonOyunYaz'da)
        }

        /// <summary>Her ~33 ms (yalnız ana menüdeyken): arka planda çok yavaş yakınlaşma, logoda nefes ve parıltı, ipucu döngüsü.</summary>
        void AnaMenuCanlandir()
        {
            if (amMenu == null || anaEkran != AnaEkran.Menu) return;
            float t = Time.realtimeSinceStartup;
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
            });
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

        void AyarlarIcerik(Yazici y)
        {
            DilAyari(y);   // u165
            // u146: şehir türü (organik varsayılan). Kayıtlar türe göre ayrı tutulur: liste yenilenir.
            y.Bolum(Dil.L("Şehir"), Dil.L("Organik: gerçek harita planından eğri sokaklı, nehirli şehir (varsayılan). Izgara: eski dama tahtası şehir. ") +
                             Dil.L("Kayıtlar şehir türüne göre ayrıdır; değiştirince o türün kayıtları görünür."));
            y.Secim(SehirTuruAdlari, SehirPlani.Aktif ? 0 : 1, v =>
            {
                SehirPlani.Ayarla(v == 0);
                setupSaveChecked = false;
                kurKayitImza = null;
            });
            y.Bolum(Dil.L("Ses"));
            SesAyarlari(y, false);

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

            y.Bolum(Dil.L("Grafik"), Dil.L("Oyun kasıyorsa kaliteyi düşür. Otomatik: oyun kare hızına bakıp kendisi ayarlar."));
            y.Secim(amKaliteAdlari, GrafikKalitesi.Ayar == GrafikKalitesi.Otomatik ? 0 : GrafikKalitesi.Ayar + 1,
                    v => GrafikKalitesi.Ayar = v == 0 ? GrafikKalitesi.Otomatik : v - 1);
            y.Kucuk(Dil.F("Kare sınırı: saniyede en çok kaç kare çizilsin. Ekranın {0} Hz; fazlası ekranda görünmez.", GrafikKalitesi.EkranHz));
            y.Secim(amKareAdlari, AmKareIndeksi(GrafikKalitesi.KareSiniriSecimi), v => GrafikKalitesi.KareSiniriSecimi = AmKareSecimi(v));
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
    /// u192: "Order Please" giriş ekranının görselleri: Resources/UI/AnaMenu/arka.png (1920×1080 sokak sahnesi) ve logo.png (saydam
    /// 3D logo). Unity'de Kurye Tycoon > Blender > Ana menü görsellerini üret (Tools/Blender/ana_menu.py). Dosya yoksa null döner;
    /// ana menü (UiAnaMenu) ve yükleme ekranı (YuklemePerdesi) o zaman eski düz görünümü çizer. Stil: Resources/UI/Arayuz/AnaMenu.uss.
    /// </summary>
    public static class AnaMenuGorselleri
    {
        static bool arandi;
        static Texture2D arka, logo, parilti;
        static StyleSheet stil;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void OyunBasi() { arandi = false; arka = null; logo = null; parilti = null; stil = null; }

        static void Ara()
        {
            if (arandi) return;
            arandi = true;
            arka = Resources.Load<Texture2D>("UI/AnaMenu/arka");
            logo = Resources.Load<Texture2D>("UI/AnaMenu/logo");
            stil = Resources.Load<StyleSheet>("UI/Arayuz/AnaMenu");
            if (stil == null) Debug.LogWarning("Kurye Tycoon · ana menü stili bulunamadı: Resources/UI/Arayuz/AnaMenu.uss");
        }

        public static Texture2D Arka { get { Ara(); return arka; } }
        public static Texture2D Logo { get { Ara(); return logo; } }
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
    }
}
