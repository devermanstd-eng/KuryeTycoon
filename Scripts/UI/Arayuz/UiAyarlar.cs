using System.Collections.Generic;
using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>
    /// Ayarlar penceresi (UI Toolkit, Yazıcı ile; eski IMGUI DrawSettings, DrawInterfaceSettings, DrawGraphicsSettings,
    /// DrawFeedbackSettings ve DrawAnlaticiAyari yerine). Üstte (kaymaz) sayfalar: Oyun · Ekonomi · Harita · Gelişmiş
    /// (sayfa GameUI.settingsPage'de; test modu her sayfanın görüntüsünü alır).
    /// Açık/kapalı ayarlar onay kutusu, seçimler şerit, sayılar kaydırıcı. Ekonomi sayfasında örnek siparişin hesabı sayı kutularında.
    /// </summary>
    public partial class GameUI
    {
        class UiAyarlar : UiSekme
        {
            Yazici y;
            U.Secenekler sayfalar;
            int gosterilenSayfa = -1;
            readonly List<string> kaliteAdlari = new List<string>();
            readonly List<string> havaAdlari = new List<string>();
            readonly List<WeatherKind> havalar = new List<WeatherKind>();
            static readonly string[] Acilar = { "0°", "90°", "180°", "270°" };
            static string[] _KarakterModlari_d; static int _KarakterModlari_s;   // u165: dil metni: oyun başında kurulur (Dil.Kur)
            static string[] KarakterModlari => Dil.Kur(ref _KarakterModlari_d, ref _KarakterModlari_s, () => new string[] { Dil.L("Işıklı"), Dil.L("Düz renk"), Dil.L("Kapalı (daire)") });
            static string[] _AracRenkModlari_d; static int _AracRenkModlari_s;   // u165: dil metni: oyun başında kurulur (Dil.Kur)
            static string[] AracRenkModlari => Dil.Kur(ref _AracRenkModlari_d, ref _AracRenkModlari_s, () => new string[] { Dil.L("Karışık (her kurye kendi rengi)"), Dil.L("Şirket rengi"), Dil.L("Tek fabrika rengi") });
            static string[] _EfektSecimleri_d; static int _EfektSecimleri_s;   // u165: dil metni: oyun başında kurulur (Dil.Kur)
            static string[] EfektSecimleri => Dil.Kur(ref _EfektSecimleri_d, ref _EfektSecimleri_s, () => new string[] { Dil.L("Kaliteye göre"), Dil.L("Açık"), Dil.L("Kapalı") });

            // Seçim şeridi sırası: kaliteye göre (−1), açık (1), kapalı (0)
            static int EfektIndeksi(int secim) => secim == GrafikKalitesi.SecimAcik ? 1 : secim == GrafikKalitesi.SecimKapali ? 2 : 0;
            static int EfektSecimi(int indeks) => indeks == 1 ? GrafikKalitesi.SecimAcik : indeks == 2 ? GrafikKalitesi.SecimKapali : GrafikKalitesi.SecimKaliteyeGore;

            // Kare sınırı şeridi: 30, 60, ekranın yenileme hızı, sınırsız
            static int KareIndeksi(int secim) => secim == 30 ? 0 : secim == 60 ? 1 : secim == GrafikKalitesi.KareSinirsiz ? 3 : 2;
            static int KareSecimi(int indeks) => indeks == 0 ? 30 : indeks == 1 ? 60 : indeks == 3 ? GrafikKalitesi.KareSinirsiz : GrafikKalitesi.KareEkran;

            protected override void Kur()
            {
                sayfalar = U.SecenekEkle(Ust(), new[] { Dil.L("Oyun"), Dil.L("Ekonomi"), Dil.L("Harita"), Dil.L("Gelişmiş") }, () => ui.settingsPage, v => { ui.settingsPage = v; Yenile(); });
                sayfalar.kok.style.marginTop = 2;
                sayfalar.kok.style.marginBottom = 8;
                y = new Yazici(ui, kok);
                kaliteAdlari.Add(Dil.L("Otomatik"));
                kaliteAdlari.AddRange(GrafikKalitesi.Adlar);
                foreach (WeatherKind wk in System.Enum.GetValues(typeof(WeatherKind))) { havalar.Add(wk); havaAdlari.Add(WeatherName(wk)); }
            }

            public override void Yenile()
            {
                var e = EconomyManager.I;
                if (e == null) return;
                sayfalar.Yenile();
                if (gosterilenSayfa != ui.settingsPage)
                {
                    gosterilenSayfa = ui.settingsPage;
                    var sv = kok.GetFirstAncestorOfType<UnityEngine.UIElements.ScrollView>();
                    if (sv != null) sv.scrollOffset = Vector2.zero;
                }
                y.Basla();
                switch (ui.settingsPage)
                {
                    case 0: Oyun(e); break;
                    case 1: Ekonomi(e); break;
                    case 2: Harita(); break;
                    default: Gelismis(); break;
                }
                y.Bitir();
            }

            static int AciIndeksi(int aci) => Mathf.Clamp(aci / 90, 0, 3);

            // ------------------------------------------------------------------ Oyun

            void Oyun(EconomyManager e)
            {
                DilAyari(y);   // u165
                y.Bolum(Dil.L("Arayüz"),
                        Dil.F("Kilitli menüler: Gelişim {0}. günde, Kampanya {1}., Grafik {2}., Destek {3}., ", Guide.GelisimDay, Guide.KampanyaDay, Guide.GrafikDay, Guide.DestekDay) +
                        Dil.F("Market {0}. günde (ya da şartı gelince), Yorumlar ilk müşteri yorumuyla açılır. \"Bütün menüleri baştan aç\" hepsini hemen açar.", Guide.MarketDay));
                y.Kucuk(Dil.L("Arayüz görünümü (v2 Neşeli: açık paneller, 3B simgeler, menü altta · Klasik: koyu, menü solda)"));
                y.Secim(HudV2Adlar, HudV2 ? 0 : 1, v => HudV2 = v == 0);
                if (HudV2) y.Onay(Dil.L("Karanlık mod (koyu paneller, açık yazı)"), KaranlikMod, v => KaranlikMod = v);   // u270
                if (HudV2) y.Onay(Dil.L("Üst çubuk düzeni (göstergeler üstte tek satırda, menü altta ortada)"), UstCubukDuzen, v => UstCubukDuzen = v);   // u273
                y.Kucuk(Dil.L("Arayüz boyutu"));
                y.Secim(UiSizeNames, UiSizeSetting, v => UiSizeSetting = v);
                y.Kaydirici(Dil.L("Kaydırma hızı"), YumusakKaydirma.HizCarpani, 0.5f, 2f, $"×{YumusakKaydirma.HizCarpani:0.0}",
                            v => YumusakKaydirma.HizCarpani = Mathf.Round(v * 10f) / 10f);   // u280
                y.Onay(Dil.L("Pencere açılınca haritayı sağa kaydır (pencere haritayı kapatmaz)"), PushMapSetting, v => PushMapSetting = v);
                y.Onay(Dil.L("Haritada teslimat kârını göster (uçan \"+0,88 €\" yazıları)"), ShowPopsSetting, v => ShowPopsSetting = v);
                SesAyarlari(y, true);
                y.Onay(Dil.L("Açıklamaları \"?\" balonu yerine hep açık göster (Kayıtlar)"), ShowAllDetails, v => ShowAllDetails = v);
                y.Onay(Dil.L("Bütün menüleri baştan aç (deneyimli oyuncular için)"), Guide.AllMenusSetting, v => Guide.AllMenusSetting = v);
                var g = Guide.I;
                if (g != null)
                    y.Dugme(g.TutorialDone ? Dil.L("Başlangıç rehberini yeniden göster") : Dil.L("Başlangıç rehberini kapat"),
                            () => { if (g.TutorialDone) g.RestartTutorial(); else g.FinishTutorial(); }, true, "kucuk-dg");
                y.Kucuk(Dil.F("Zorluk: {0} (yeni oyun kurarken seçilir)", Difficulty.Name(Difficulty.Level)));

                y.Bolum(Dil.L("Olay anlatıcısı"));
                y.Secim(Anlatici.Adlar, (int)Anlatici.Secili, v => Anlatici.Secili = (Anlatici.Tur)v);
                y.Kucuk(Anlatici.Aciklamalar[(int)Anlatici.Secili]);
                if (Senaryo.Secili != Senaryo.Tur.Klasik)
                    y.Kucuk(Dil.F("Oyun türü: {0}", Senaryo.Adlar[(int)Senaryo.Secili]) + (Senaryo.HedefVar ? $" · {Senaryo.IlerlemeYazisi}" : ""));

                y.Bolum(Dil.L("Zaman ve raporlar"));
                y.Onay(Dil.F("Gece 00:00–05:00 arası zaman kendiliğinden {0:0} kat hızlı geçsin (en fazla 64×)", GameClock.NightSpeed), GameClock.NightFast, v => GameClock.NightFast = v);
                y.Onay(Dil.L("Her gece gün sonu raporunu göster (oyun duraklar)"), e.showDailyReport, v => e.showDailyReport = v);
                y.Onay(Dil.L("Her Pazar gecesi haftalık raporu göster"), e.showWeeklyReport, v => e.showWeeklyReport = v);

            }

            // ------------------------------------------------------------------ Ekonomi

            void Ekonomi(EconomyManager e)
            {
                y.Bolum(Dil.L("Fiyatlandırma (müşteriden alınan teslimat ücreti)"),
                        Dil.L("Teslimat ücreti = taban + km ücreti × km. Bu, siparişi büyük ihtimalle götürecek kuryenin ") +
                        Dil.L("(o ağırlığı taşıyabilen ve müsait en ucuz kurye) ücreti + min. kâr − komisyonu karşılamıyorsa fark 'ek' olarak eklenir. ") +
                        Dil.L("Zararına iş yine yapılmaz: kâr bırakmayan kuryeye sipariş atanmaz, uygun kurye beklenir. Ücret yükseldikçe vazgeçen müşteri artar.\n\n") +
                        Dil.F("Atamada min. kâr: kuryeye ödeme sonrası şirkete en az bu kadar kalmalı. {0:0} dakikadan uzun bekleyen ", e.relaxAfterMinutes) +
                        Dil.L("siparişte şart 0'a iner, böylece sipariş iptal olmaz."));
                y.Kaydirici(Dil.L("Taban ücret"), e.baseFee, 200, 1500, Ft(e.baseFee), v => e.baseFee = Mathf.RoundToInt(v / 10f) * 10);
                y.Kaydirici(Dil.L("Km başı"), e.feePerKm, 0, 400, Ft(e.feePerKm), v => e.feePerKm = Mathf.RoundToInt(v / 10f) * 10);
                y.Kaydirici(Dil.L("Min. kâr / sipariş"), e.minProfit, 0, 1000, Ft(e.minProfit), v => e.minProfit = Mathf.RoundToInt(v / 50f) * 50);
                y.Kaydirici(Dil.L("Atamada min. kâr"), e.minAssignProfit, 0, 600, Ft(e.minAssignProfit), v => e.minAssignProfit = Mathf.RoundToInt(v / 10f) * 10);

                // Örnek sipariş: ayarların kâra etkisi tek bakışta
                const int sepet = 5000;
                const int kare = 15;
                int komisyon = Mathf.RoundToInt(sepet * 0.22f);
                int ucret = e.QuoteDeliveryFee(komisyon, kare, 2f);
                int odeme = e.ExpectedCourierPay(kare, 2f);
                int kar = komisyon + ucret - odeme;
                y.Kucuk(Dil.F("Örnek sipariş (şu anki ayarlarla): sepet {0}, komisyon %22, mesafe {1}", Ft(sepet), GameData.KmText(kare)));
                y.KutularBasla();
                y.Kutu(Dil.L("Komisyon"), Ft(komisyon));
                y.Kutu(Dil.L("Teslimat ücreti"), Ft(ucret));
                y.Kutu(Dil.L("Kuryeye"), "−" + Ft(odeme), Dil.L("muhtemel kurye"));
                y.Kutu("Kâr", Ft(kar), null, MoneyColor(kar));
                y.KutularBitir();

                // Hizmet seviyeleri: ekspres ve planlı teslimat
                var hz = HizmetSeviyeleri.I;
                if (hz != null)
                {
                    y.Bolum(Dil.L("Hizmet seviyeleri"),
                            Dil.L("Standart teslimatın yanında müşteriye iki seçenek daha sunabilirsin.\n\n") +
                            Dil.F("Ekspres: müşteri ek ücret öder, sipariş {0:0} dakikada teslim sözüyle gelir ve atamada öne geçer. ", HizmetSeviyeleri.EkspresSoz) +
                            Dil.L("Sadece 30 dakikada yetişebilecek siparişlerde (hazırlık ve yol kısa) sunulur. Aceleci müşteriler daha çok seçer, ücret arttıkça seçen azalır. ") +
                            Dil.L("Geç kalırsan ekspres ücreti müşteriye iade edilir ve puan daha çok düşer; zamanında gelirse müşteri çok memnun kalır.\n\n") +
                            Dil.L("Planlı teslimat: müşteri 1–2 saat sonraki bir saat aralığını seçer, küçük bir indirim alır. Yoğun saatte \"kurye yok\" görüp ") +
                            Dil.L("vazgeçecek müşterilerin bir kısmı planlıya döner (sipariş kaçmaz); yoğun saatte bazıları da kendiliğinden sonraki saati seçer. ") +
                            Dil.L("Planlı sipariş saati gelene kadar kuryeye atanmaz: talep yoğun saatten sakin saate kayar."));
                    y.Onay(Dil.F("Ekspres teslimat ({0:0} dk garanti)", HizmetSeviyeleri.EkspresSoz), hz.ekspresAcik, v => hz.ekspresAcik = v);
                    if (hz.ekspresAcik)
                    {
                        y.Kaydirici(Dil.L("Ekspres ücreti"), hz.ekspresUcret, 200, 2000, Ft(hz.ekspresUcret), v => hz.ekspresUcret = Mathf.RoundToInt(v / 50f) * 50);
                        int ekBugun = hz.ekspresBugun, ekDun = hz.ekspresDun;
                        y.KV(Dil.L("Bugün / dün"), Dil.F("{0} ekspres ({1} geç) · dün {2} ({3} geç)", ekBugun, hz.ekspresGecBugun, ekDun, hz.ekspresGecDun));
                        y.KV(Dil.L("Ekspres geliri (dün)"), Dil.F("{0} − iade {1}", Ft(hz.ekspresGelirDun), Ft(hz.ekspresIadeDun)));
                        if (ekDun >= 5 && hz.ekspresGecDun > ekDun * 0.25f)
                            y.Uyari(Dil.L("Dün ekspres siparişlerin dörtte birinden fazlası geç kaldı: iadeler geliri yiyor ve puanı düşürüyor. Kurye sayısını artır ya da ücreti yükselt."));
                    }
                    y.Onay(Dil.L("Planlı teslimat (müşteri sonraki bir saati seçebilir)"), hz.planliAcik, v => hz.planliAcik = v);
                    if (hz.planliAcik)
                    {
                        y.Kaydirici(Dil.L("Planlı indirimi"), hz.planliIndirim, 0, 800, Ft(hz.planliIndirim), v => hz.planliIndirim = Mathf.RoundToInt(v / 50f) * 50);
                        y.KV(Dil.L("Bugün / dün"), Dil.F("{0} planlı ({1} yoğunluktan kurtarıldı) · dün {2} ({3})", hz.planliBugun, hz.planliKurtarilanBugun, hz.planliDun, hz.planliKurtarilanDun));
                    }
                }

                y.Bolum(Dil.L("Kurye ücretleri (araca göre)"));
                y.Tablo(new[] { Dil.L("Araç"), Dil.L("Paket başı"), Dil.L("Km başı") }, true);
                foreach (var v in GameData.Vehicles)
                    y.Tablo(new[] { v.name, Ft(v.basePay), Ft(v.payPerKm) }, false, null, null, Dil.F("{0} taşır: {1}", v.name, GameData.CarryText(v)));

                y.Bolum(Dil.L("Kurye bonusları"), Dil.L("Yüksek bonus moral ve daha çok kurye kaydı getirir ama kârı düşürür. Bonus = hava bonusu + saat bonusu, çarpanla çarpılır."));
                y.Kaydirici(Dil.L("Bonus çarpanı"), e.bonusMultiplier, 0.5f, 2f, $"×{e.bonusMultiplier:0.00}", v => e.bonusMultiplier = Mathf.Round(v * 100f) / 100f);
                y.KV(Dil.L("Şu anki bonus"), Dil.F("{0} (hava {1} + saat {2})", Ft(e.CurrentBonus), Ft(WeatherSystem.I != null ? WeatherSystem.I.WeatherBonus : 0), Ft(e.TimeBonus())));

                y.Bolum(Dil.L("Vergi"), Sade.SurprizVergi
                    ? Dil.L("31 Aralık'ta (gelir − giderler) üzerinden ödenir; giderler vergiden düşülür. Yıl içinde de habersiz vergi ve harçlar çıkar: ") +
                      Dil.L("yerel işletme vergisi, KDV farkı, vergi denetimi, belediye harcı, iş güvenliği fonu. Bazen de vergi iadesi gelir. Kasanda her zaman biraz yedek para tut.")
                    : Dil.L("Yıl sonunda yılın kârı (gelir − giderler) üzerinden kademeli vergi ödenir; giderler vergiden düşülür. ") +
                      Dil.L("3 ayda bir geçici vergi peşin istenir (Finans > Vergi)."));
                y.Kucuk(EconomyManager.TaxBracketText);
                y.Yardim(Dil.L("Kârın her dilimi kendi oranıyla vergilenir: şirket büyüdükçe kârın üst kısmından daha yüksek oranda vergi ödenir."));
            }

            // ------------------------------------------------------------------ Harita

            void Harita()
            {
                y.Bolum(Dil.L("Grafik"), Dil.L("Oyun kasıyorsa kaliteyi düşür. Otomatik: oyun kare hızına bakıp kendisi ayarlar. ") +
                                  Dil.L("Yüksek: yumuşak gölgeler, ortam gölgesi, maket bulanıklığı, ışıma. Düşük: sert gölgeler, daha düşük çözünürlük, ") +
                                  Dil.L("gece daha az lamba ışığı. Maket bulanıklığı ve ortam gölgesi aşağıdan ayrıca açılıp kapatılabilir."));
                y.Secim(kaliteAdlari, GrafikKalitesi.Ayar == GrafikKalitesi.Otomatik ? 0 : GrafikKalitesi.Ayar + 1,
                        v => GrafikKalitesi.Ayar = v == 0 ? GrafikKalitesi.Otomatik : v - 1);
                string fps = GrafikOlcer.I != null && GrafikOlcer.I.Fps > 0f ? Dil.F(" · şu an ~{0:0} FPS", GrafikOlcer.I.Fps) : "";
                string oto = GrafikKalitesi.Ayar == GrafikKalitesi.Otomatik ? Dil.F("Otomatik → {0}", GrafikKalitesi.Adlar[GrafikKalitesi.Seviye]) : GrafikKalitesi.Adlar[GrafikKalitesi.Seviye];
                y.Kucuk(Gorsel3D.Active ? Dil.F("Geçerli: {0}{1}", oto, fps) : Dil.F("3D ışık kapalı (eski düz görünüm){0}", fps));
                y.Onay(Dil.L("Ekranda FPS göster (üst orta: kare hızı ve en uzun kare)"), FpsGostergesi.Acik, v => FpsGostergesi.Acik = v);
                y.Kucuk(Dil.F("Kare sınırı: saniyede en çok kaç kare çizilsin. Ekranın {0} Hz; fazlası ekranda görünmez. ", GrafikKalitesi.EkranHz) +
                        Dil.L("Sınırsız: ekran kartı hep tam güçte çalışır (dizüstü ısınır)."));
                y.Secim(new[] { "30", "60", Dil.F("Ekran ({0})", GrafikKalitesi.EkranHz), Dil.L("Sınırsız") }, KareIndeksi(GrafikKalitesi.KareSiniriSecimi),
                        v => GrafikKalitesi.KareSiniriSecimi = KareSecimi(v));
                if (Gorsel3D.Active)
                {
                    int ts = GrafikKalitesi.TiltShiftModu;
                    y.Kucuk(Dil.L("Maket bulanıklığı (tilt-shift): ekranın uzak kenarı hafif bulanık, şehir minyatür maket gibi. Şu an: ") +
                            (ts == 2 ? Dil.L("açık (iki kenar)") : ts == 1 ? Dil.L("açık") : Dil.L("kapalı")));
                    y.Secim(EfektSecimleri, EfektIndeksi(GrafikKalitesi.TiltShiftSecimi), v => GrafikKalitesi.TiltShiftSecimi = EfektSecimi(v));
                    // u245 deneme: yeni görünüm (boyalı resim)
                    y.Onay(Dil.L("Yeni görünüm (deneme): şehir boyalı resim gibi; fırça, mürekkep kenarı, kâğıt dokusu, serin ışık, en üst grafik kalitesi (kare hızı düşer). Bina ve zemin renkleri oyun yeniden açılınca değişir"),
                           YeniGorunum.Acik, v => { YeniGorunum.Acik = v; GrafikKalitesi.Uygula(); });
                    y.Kucuk(Dil.L("Ortam gölgesi (SSAO): binaların, ağaçların ve araçların yere bastığı yerde yumuşak temas gölgesi. Şu an: ") +
                            (GrafikKalitesi.OrtamGolgesi ? Dil.L("açık") : Dil.L("kapalı")));
                    y.Secim(EfektSecimleri, EfektIndeksi(GrafikKalitesi.OrtamGolgesiSecimi), v => GrafikKalitesi.OrtamGolgesiSecimi = EfektSecimi(v));
                }
                y.Onay(Dil.L("Çayır çimi: yakından bakınca rüzgârla dalgalanan çimen ve kır çiçekleri (kapatmak performansı artırır)"), Cim.Acik, v => Cim.Acik = v);
                if (Cim.Acik)
                    y.Onay(Dil.L("Gerçekçi çim (deneme): yaprak geometrisi yerine dokulu çim kartları; hemen uygulanır"), Cim.Gercekci, v => Cim.Gercekci = v);
                y.Onay(Dil.L("Gerçek ışık ve gölge (3D). Kapatınca eski düz görünüm; oyunu yeniden başlatınca uygulanır"), Gorsel3D.Enabled, v => Gorsel3D.Enabled = v);

                y.Bolum(Dil.L("Harita"));
                y.Onay(Dil.L("Yer adlarını göster (park, nehir, AVM, bölgeler)"), ShowLandmarks, v => ShowLandmarks = v);
                y.Onay(Dil.L("Gece ve gündüz: akşam turuncu ışık, gece karanlık, pencere ışıkları ve sokak lambaları"), DayNight.Enabled, v => DayNight.Enabled = v);
                y.Onay(Dil.L("Hava efektleri: yağmur, kar, rüzgâr, güneş, şimşek, kar örtüsü"), WeatherFx.Enabled, v => WeatherFx.Enabled = v);
                if (WeatherFx.Enabled && WeatherSystem.I != null)
                {
                    y.Kucuk(Dil.L("Havayı dene:"));
                    y.Secim(havaAdlari, havalar.IndexOf(WeatherSystem.I.Current), v => WeatherSystem.I.Restore(havalar[v]), true);
                }
                y.Onay(Dil.L("Trafik: arabalar, otobüsler, yayalar (kapatmak performansı artırır)"), Traffic.Enabled,
                       v => { Traffic.Enabled = v; if (Traffic.I != null) Traffic.I.Build(); });
                if (Traffic.Enabled)
                {
                    int nv = Traffic.PackVehicleCount, np = Traffic.PackPeopleCount;
                    y.Kucuk(nv + np > 0
                        ? Dil.F("Şehir paketinden {0} araç ve {1} insan modeli kullanılıyor.", nv, np)
                        : Dil.L("Şehir paketinin araç ve insanları kurulu değil: basit kutular kullanılıyor. (Kurye Tycoon > Şehir Paketini Kur'u tekrar çalıştır.)"));
                    if (nv > 0)
                    {
                        y.Kucuk(Dil.L("Araç yönü düzeltme (burnu ters gidiyorsa):"));
                        y.Secim(Acilar, AciIndeksi(Traffic.FacingOffset), v => { Traffic.FacingOffset = v * 90; if (Traffic.I != null) Traffic.I.Build(); });
                    }
                }
                y.Onay(Dil.L("Perspektif kamera (derinlik hissi; kapalıysa düz/ortografik)"), MapCamera.PerspectiveSetting, v => MapCamera.PerspectiveSetting = v);
            }

            // ------------------------------------------------------------------ Gelişmiş

            void Gelismis()
            {
                y.Bolum(Dil.L("3D şehir paketi"), Dil.L("Şehir paketi kurulumu ve bina/yol yönleri. Geliştirme sırasında paket kurmak için."));
                int nb = City3D.PackBuildingCount, nt = City3D.PackTreeCount;
                if (nb == 0)
                    y.Kucuk(Dil.L("Şehir paketi kurulu değil: yakınlaştırınca basit kutu binalar görünür. Kurmak için Asset Store'dan şehir paketini ") +
                            Dil.L("(ör. SimplePoly City) içe aktar, sonra Unity menüsünden Kurye Tycoon > Şehir Paketini Kur. (Ayrıntı KURULUM.md'de.)"));
                else
                {
                    y.Kucuk(Dil.F("Şehir paketi: {0} bina, {1} ağaç.", nb, nt));
                    y.Onay(Dil.L("Paketin binalarını kullan (kapalıysa kutu binalar)"), City3D.UsePack, v => { City3D.UsePack = v; SehriYenidenKur(); });
                    y.Kucuk(Dil.L("Bina cephesi düzeltme (arkası yola bakıyorsa 180°, yanı bakıyorsa 90° ya da 270°):"));
                    y.Secim(Acilar, AciIndeksi(City3D.FrontOffset), v => { City3D.FrontOffset = v * 90; SehriYenidenKur(); });
                    if (City3D.PackRoadsOk)
                    {
                        y.Onay(Dil.L("Paketin yollarını ve kaldırımlarını kullan"), City3D.UseRoads, v => { City3D.UseRoads = v; SehriYenidenKur(); });
                        if (City3D.UseRoads)
                        {
                            string[] turler = { Dil.L("Düz yol"), Dil.L("Köşe"), Dil.L("T kavşak") };
                            for (int k = 0; k < 3; k++)
                            {
                                int tur = k;
                                y.Kucuk(Dil.F("{0} yönü:", turler[k]));
                                y.Secim(Acilar, AciIndeksi(City3D.RoadOffset(tur)), v => { City3D.SetRoadOffset(tur, v * 90); SehriYenidenKur(); });
                            }
                            y.Kucuk(Dil.L("Yol çizgileri yola dik duruyorsa ya da köşeler/kavşaklar yanlış yöne açılıyorsa ilgili türün yönünü değiştir."));
                        }
                    }
                }

                y.Bolum(Dil.L("Kurye karakterleri (3D)"));
                if (CharacterVisuals.StilizeVar)
                {
                    y.Onay(Dil.L("Stilize kurye (oyunun kendi modeli; bisikletliler bisiklette)"), CharacterVisuals.Stilize,
                           v => { CharacterVisuals.Stilize = v; CharacterVisuals.Refresh(); });
                    y.Kucuk(Dil.L("Kapalıyken kuryeler eski karakter paketinden (City People) karışık görünür. Rakip kuryeler ve dükkan çalışanları hep o paketten."));
                }
                int adet = CharacterVisuals.Count;
                if (adet == 0)
                {
                    if (!CharacterVisuals.StilizeVar)
                        y.Kucuk(Dil.L("Karakter modeli bulunamadı; kuryeler daire olarak çiziliyor. Kurmak için: Asset Store'dan karakter paketini içe aktar, ") +
                            Dil.L("sonra Unity menüsünden Kurye Tycoon > Karakterleri Kur. (Ayrıntı KURULUM.md'de.)"));
                }
                else
                {
                    if (CharacterVisuals.HasWalkAnimation) y.Kucuk(Dil.F("{0} karakter modeli yüklü · yürüme animasyonu kurulu", adet));
                    else y.Uyari(Dil.F("{0} karakter modeli yüklü · yürüme animasyonu KURULU DEĞİL (Unity menüsü: Kurye Tycoon > Karakter Animasyonlarını Kur)", adet));
                }
                if (adet > 0 || CharacterVisuals.StilizeVar)
                {
                    y.Secim(KarakterModlari, CharacterVisuals.Mode, v => { CharacterVisuals.Mode = v; CharacterVisuals.Refresh(); });
                    y.Kucuk(Dil.L("Karakterler siyah/karanlık görünürse \"Düz renk\"i seç. Pembe görünürse malzemeler projenin render pipeline'ına çevrilmeli (KURULUM.md)."));
                }

                y.Bolum(Dil.L("Kurye arabaları (VW Polo 6N2)"));
                if (!CharacterVisuals.CarAvailable)
                    y.Kucuk(Dil.L("Araç modeli bulunamadı (Unity menüsü: Kurye Tycoon > Blender Binalarını Prefab Yap)."));
                else
                {
                    y.Kucuk(Dil.L("Arabalı kuryeler haritada Polo ile gezer: tekerler döner, durunca kapı ve bagaj açılır, yağışta silecekler çalışır, ") +
                            Dil.F("karanlıkta farlar yanar. Renk: Polo 6N2'nin {0} fabrika renginden.", AracRenkleri.Polo6N2.Length));
                    y.Secim(AracRenkModlari, AracRenkleri.Mod, v => { AracRenkleri.Mod = v; CharacterVisuals.Refresh(); }, true);
                    if (AracRenkleri.Mod == 2)
                    {
                        int i = AracRenkleri.Secili;
                        var rk = AracRenkleri.Polo6N2[i];
                        y.SatirBasla();
                        y.Dugme("◀", () => { AracRenkleri.Secili--; CharacterVisuals.Refresh(); }, true, "kucuk-dg");
                        y.Yazi(Dil.F("<color=#{0}>■■■</color>  {1} ({2}) · {3}/{4}", ColorUtility.ToHtmlStringRGB(AracRenkleri.Renk(i)), rk.ad, rk.kod, i + 1, AracRenkleri.Polo6N2.Length), "kucuk");
                        y.Dugme("▶", () => { AracRenkleri.Secili++; CharacterVisuals.Refresh(); }, true, "kucuk-dg");
                        y.SatirBitir();
                    }
                }

                y.Bolum(Dil.L("Hata ayıklama raporu"),
                        Dil.L("Oyunun o anki bütün durumunu (kasa, gider dökümü, günlük geçmiş, kuryeler, dükkanlar, siparişler, geliştirmeler, ") +
                        Dil.L("iptal ve kaçan sipariş sebepleri, son bildirimler ve kaydın tamamı) tek bir metin dosyasına yazar. ") +
                        Dil.L("Sorunları bulmak için bu dosyayı gönder. Kısayol: F9."));
                y.SatirBasla();
                y.Dugme(Dil.L("Hata ayıklama raporu oluştur"), () => { if (DebugReport.I != null) DebugReport.I.Write(true); }, true, "vurgu");
                y.Dugme(Dil.L("Klasörü aç"), DebugReport.OpenFolder, true, "kucuk-dg");
                y.SatirBitir();
                y.Kucuk(DebugReport.I != null && DebugReport.I.lastPath != "" ? Dil.F("Son rapor: {0}", DebugReport.I.lastPath) : Dil.F("Klasör: {0}", DebugReport.Folder));

                var stats = StatsHistory.I;
                if (stats != null)
                {
                    y.Bolum(Dil.L("Denge kaydı (CSV)"),
                            Dil.L("Teslimat, iptal, gelir, gider, kâr, kasa, itibar, kurye ve dükkan sayısı her gece bir satır olarak yazılır. ") +
                            Dil.L("Excel ya da Google Sheets ile açılır (ayraç ';'). Her oyun oturumu yeni bir dosya açar, kayıttan devam edilen ") +
                            Dil.L("oyunun eski günleri de içine yazılır."));
                    y.Onay(Dil.L("Her gün sonunda verileri CSV dosyasına yaz (test ve denge için)"), stats.writeCsv, v => stats.writeCsv = v);
                    y.Kucuk(string.IsNullOrEmpty(stats.CsvPath) ? Dil.F("Klasör: {0}", StatsHistory.CsvFolder) : Dil.F("Dosya: {0}", stats.CsvPath));
                    y.Dugme(Dil.L("Klasörü aç"), () =>
                    {
                        System.IO.Directory.CreateDirectory(StatsHistory.CsvFolder);
                        Application.OpenURL(new System.Uri(StatsHistory.CsvFolder).AbsoluteUri);
                    }, true, "kucuk-dg");
                }
            }
        }

        /// <summary>u153: ayar değişince şehir yükleme ekranının arkasında yeniden kurulur (City3D.PerdeliYenidenKur).</summary>
        static void SehriYenidenKur() { if (City3D.I != null) City3D.I.PerdeliYenidenKur(); }

        /// <summary>
        /// u162: üç ses kanalı (müzik, şehir ve hava sesleri, efektler): açık/kapalı + seviye. Ayarlar penceresi ve ana menü Ayarlar'ı
        /// aynı satırları kullanır. dene = true: efektler için "Sesi dene" düğmesi.
        /// </summary>
        /// <summary>
        /// u165: oyun dili. İki dilde de okunsun diye başlık ve not her iki dilde yazılır (Dil.L ile sarılmaz). Değişiklik oyun yeniden
        /// açılınca tamamen geçerli olur (bazı listeler açılışta bir kez kurulur; Dil.cs).
        /// </summary>
        static void DilAyari(Yazici y)
        {
            y.Bolum("Dil · Language");   // dil:yok
            // u167: seçince hemen geçerli (arayüz yeni dille yeniden kurulur); kart tıklaması bitince, bir sonraki karede
            y.DilSecim(System.Array.IndexOf(Dil.Diller, Dil.Bul(Dil.Aktif)), v => DilDegistirSonra(Dil.Diller[v].tur));
        }

        /// <summary>u167: dil değişimi tıklama olayının içinde değil, bir sonraki karede yapılır (eski arayüz olayı bitirsin).</summary>
        static void DilDegistirSonra(Dil.Tur t)
        {
            if (t == Dil.Aktif) return;
            if (GameBootstrap.I != null) GameBootstrap.I.SonrakiKarede(() => Dil.Degistir(t));
            else Dil.Degistir(t);
        }

        static void SesAyarlari(Yazici y, bool dene)
        {
            y.Onay(Dil.L("Müzik"), Muzik.Acik, v => Muzik.Acik = v);
            if (Muzik.Acik)
                y.Kaydirici(Dil.L("Müzik seviyesi"), Muzik.Seviye, 0f, 1f, $"%{Muzik.Seviye * 100f:0}", v => Muzik.Seviye = v);
            y.Onay(Dil.L("Şehir ve hava sesleri (trafik, yağmur, rüzgâr, kuşlar, cırcır böcekleri)"), OrtamSesleri.Acik, v => OrtamSesleri.Acik = v);
            if (OrtamSesleri.Acik)
                y.Kaydirici(Dil.L("Şehir sesi seviyesi"), OrtamSesleri.Seviye, 0f, 1f, $"%{OrtamSesleri.Seviye * 100f:0}", v => OrtamSesleri.Seviye = v);
            y.Onay(Dil.L("Efekt sesleri (tıklama, satın alma, teslimat, bildirim)"), GameSounds.Enabled, v => GameSounds.Enabled = v);
            if (GameSounds.Enabled)
            {
                y.Kaydirici(Dil.L("Efekt seviyesi"), GameSounds.Volume, 0f, 1f, $"%{GameSounds.Volume * 100f:0}", v => GameSounds.Volume = v);
                if (dene) y.Dugme(Dil.L("Sesi dene"), () => GameSounds.Play(Sfx.SatinAl), true, "kucuk-dg");
            }
        }
    }
}
