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

        readonly List<Vector2Int> amCozunurlukler = new List<Vector2Int>();
        readonly List<string> amCozunurlukAdlari = new List<string>();
        readonly List<string> amKaliteAdlari = new List<string>();
        string[] amKareAdlari;

        static string[] _EkranModuAdlari_d; static int _EkranModuAdlari_s;   // u165: dil metni: oyun başında kurulur (Dil.Kur)
        static string[] EkranModuAdlari => Dil.Kur(ref _EkranModuAdlari_d, ref _EkranModuAdlari_s, () => new string[] { Dil.L("Tam ekran"), Dil.L("Pencereli tam ekran"), Dil.L("Pencere") });
        static readonly FullScreenMode[] EkranModlari = { FullScreenMode.ExclusiveFullScreen, FullScreenMode.FullScreenWindow, FullScreenMode.Windowed };

        // ------------------------------------------------------------------ kurulum (KurulumKokKur'dan bir kez)

        void AnaMenuKur(VisualElement root)
        {
            // 1) Ana menü
            amMenu = U.El(root, "kurulum-zemin", "anamenu-zemin");
            kurSeritler.Add(U.Gecirgen(amMenu, "kurulum-serit"));
            var orta = U.Gecirgen(amMenu, "anamenu-orta");
            U.Kalin(orta, "KURYE", "anamenu-logo-ust");
            U.Kalin(orta, "TYCOON", "anamenu-logo");
            U.Yazi(orta, Dil.L("Kendi kurye şirketini kur, faturaları öde, şehrin en büyüğü ol."), "anamenu-slogan");
            amHata = U.Yazi(orta, "", "kurulum-hata", "anamenu-hata");
            var liste = U.El(orta, "anamenu-liste");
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
            U.Yazi(amMenu, DebugReport.CodeVersion, "anamenu-surum");

            // 2) Kayıtlar
            amKayit = U.El(root, "kurulum-zemin", "anamenu-ekran");
            kurSeritler.Add(U.Gecirgen(amKayit, "kurulum-serit"));
            EkranUstKur(amKayit, Dil.L("KURYE TYCOON · KAYITLAR"), Dil.L("Kayıtlı oyunlar"),
                        Dil.L("Bir kaydı yükle ya da boş bir yuvada yeni şirket kur. Oyun her gece kendini o yuvaya kaydeder."));
            var kayitGovde = KurKaydir(amKayit, "anamenu-govde");
            amKayitHata = U.Yazi(kayitGovde, "", "kurulum-hata");
            kurKayitKap = U.El(kayitGovde, "kurulum-kayitlar", "anamenu-kayitlar");
            kurKayitImza = null;   // liste yeni kapta yeniden kurulsun

            // 3) Ayarlar
            amAyar = U.El(root, "kurulum-zemin", "anamenu-ekran");
            kurSeritler.Add(U.Gecirgen(amAyar, "kurulum-serit"));
            EkranUstKur(amAyar, Dil.L("KURYE TYCOON · AYARLAR"), Dil.L("Ayarlar"),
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
            }
            else if (anaEkran == AnaEkran.Ayarlar && ay != null)
            {
                ay.Basla();
                AyarlarIcerik(ay);
                ay.Bitir();
            }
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
}
