using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Kurye telefonu (UI Toolkit; eski IMGUI CourierPhone.cs yerine): haritada kuryeye tıklayınca sağdan kayarak açılan,
    /// gerçek kurye uygulamalarına benzeyen ekran. Pencere katmanında (katPencere), açık pencerenin üstünde durur.
    /// Ekranlar: Ana ekran (harita + alt panel: teklif / aktif görev / yoğunluk; görevdeyken altta sabit durum hapı), Menü,
    /// İstatistikler, Ekstra kazan, Analizler, Finans, Sigorta, Profil, Gelen kutusu, Destek, Önceki görev.
    /// Görev ekranı ve düğmeleri (gecikme bildir, destek, iptal, çevrimdışı saati) UiTelefonGorev.cs'te; parçalar UiTelefonParcalar.cs'te.
    /// İçerik 8 Hz'de (ve tıklayınca hemen) yenilenir; kayma ve harita her karede.
    /// </summary>
    public partial class GameUI
    {
        enum PhoneScreen { Home, Menu, Stats, Earn, Insights, Finance, Insurance, Profile, Inbox, Support, PrevTask }

        PhoneScreen phoneScreen = PhoneScreen.Home;
        int statsTab;               // 0 bugün, 1 hafta, 2 ay
        int supportOpen = -1;       // açık destek konusu
        float phoneAnim;            // 0 → 1: telefon sağdan kayarak gelir
        Courier phoneAnimFor;

        // ---------- Renkler (koyu mürekkep tema, 16.11 akşam: kömür ekran, açık yazı, şirket rengi vurgulu) ----------
        // Eskiden koyu lacivert uygulama temasıydı; arayüzün geri kalanıyla aynı sıcak kömür tonlarına geçti.
        // Toon turu (deneme): toon açıkken (U.Toon) aynı kademeler düz lacivert / lavanta; kapalıyken "Asil" sabitleri aynen.
        static readonly Color PBgAsil = new Color32(30, 27, 25, 255), PBgToon = new Color32(30, 28, 66, 255);
        static readonly Color PSheetAsil = new Color32(37, 33, 31, 255), PSheetToon = new Color32(36, 34, 80, 255);
        static readonly Color PCardAsil = new Color32(50, 45, 41, 255), PCardToon = new Color32(56, 53, 118, 255);
        static readonly Color PLineAsil = new Color(1f, 0.94f, 0.87f, 0.08f), PLineToon = new Color(0.59f, 0.59f, 0.87f, 0.28f);
        static readonly Color PDimAsil = new Color32(178, 166, 152, 255), PDimToon = new Color32(190, 190, 236, 255);
        static Color PBg => U.Toon ? PBgToon : PBgAsil;
        static Color PSheet => U.Toon ? PSheetToon : PSheetAsil;
        static Color PCard => U.Toon ? PCardToon : PCardAsil;
        static Color PLine => U.Toon ? PLineToon : PLineAsil;
        static Color PDim => U.Toon ? PDimToon : PDimAsil;
        static Color PAccent => Color.Lerp(CompanyProfile.Primary, Color.white, 0.32f);
        static readonly Color PGreen = new Color(0.45f, 0.85f, 0.45f);
        static readonly Color PRed = new Color(0.98f, 0.45f, 0.40f);
        static readonly Color PKoyu = new Color(0.04f, 0.04f, 0.03f);   // açık zemin (şirket rengi hap) üstündeki yazı

        // ---------- Haritanın sağındaki kartlar (telefon, bina kartı) ----------
        const float TelGenislik = 340f, BinaGenislik = 370f, SagKartKenar = 18f;

        /// <summary>
        /// Sağdaki kart (kurye telefonu ya da bina kartı) açıksa ekranın sağından kapladığı genişlik (kenar ve boşlukla); yoksa 0.
        /// Sağ üstteki durum kartları ve bildirimler buna göre sola kayar.
        /// </summary>
        float SagKartGenisligi => popupCourier != null ? SagKartKenar + TelGenislik + 12f : InfoOpen ? SagKartKenar + BinaGenislik + 12f : 0f;

        /// <summary>Kurye telefonunu açar (haritada tıklama, Kuryeler penceresi, uyarılar, büyük kart).</summary>
        void TelefonAc(Courier c)
        {
            popupCourier = c;
            CloseInfo();
            telKirli = true;
        }

        void TelefonSayfa(PhoneScreen s)
        {
            phoneScreen = s;
            supportOpen = -1;
            telKaydirSifirla = true;
            telKirli = true;
        }

        // ====================================================================== kurulum

        VisualElement telKok, telEkran, telAna, telMenu, telAlt, telSheet, telZilNokta, telPil, telPilDolu;
        TelHarita telHarita;
        TelHap telDurumHap;
        ScrollView telAnaKaydir, telMenuKaydir, telAltKaydir;
        Yazici telAnaY, telMenuY, telAltY;
        Label telSaat, telAltBaslik;
        bool telKirli = true, telKaydirSifirla;
        float telSonYukseklik = -1f;

        void UiTelefonKur()
        {
            // u106: telefon kendi katmanında (katTel): HUD v2'nin açık teması (.hud-v2) bu katmana verilmez, telefon her görünümde
            // klasik koyu halindedir. İçeriği kurulurken / yenilenirken palet de klasiğe alınır (UiTelefonYenile).
            telKok = U.El(katTel, "tel");
            telKok.style.width = TelGenislik;
            telKok.style.top = TopBar + 14f;
            // Bir şeye tıklanınca içerik hemen yenilensin (8 Hz'i beklemeden)
            telKok.RegisterCallback<PointerUpEvent>(_ => telKirli = true, TrickleDown.TrickleDown);

            U.Gecirgen(telKok, "tel-golge");
            TelTus(true, 120f, 46f);
            TelTus(true, 176f, 46f);
            TelTus(false, 150f, 70f);
            var govde = U.El(telKok, "tel-govde");
            telEkran = U.El(govde, "tel-ekran");

            // Ana ekran: harita, üstünde menü / zil / kapat, altta kaydırılan panel ve sabit durum hapı
            telAna = U.Gecirgen(telEkran, "tel-sayfa");
            telHarita = new TelHarita();
            telAna.Add(telHarita);
            TelYuvarlak(telAna, TelSimgeTur.Menu, () => TelefonSayfa(PhoneScreen.Menu), "tel-harita-dg").style.left = 16f;
            TelYuvarlak(telAna, TelSimgeTur.Zil, () => TelefonSayfa(PhoneScreen.Inbox), "tel-harita-dg").style.right = 64f;
            telZilNokta = U.Gecirgen(telAna, "tel-zil-nokta");
            TelYuvarlak(telAna, TelSimgeTur.Kapat, TelefonKapat, "tel-harita-dg").style.right = 16f;
            telSheet = U.El(telAna, "tel-sheet");
            U.Gecirgen(telSheet, "tel-tutamak");
            telAnaKaydir = TelKaydirici(telSheet);
            telAnaY = new Yazici(this, telAnaKaydir.contentContainer);
            telDurumHap = new TelHap();
            telDurumHap.AddToClassList("tel-durum-hap");
            telSheet.Add(telDurumHap);

            // Menü
            telMenu = U.Gecirgen(telEkran, "tel-sayfa", "tel-liste-sayfa");
            TelUstSatir(telMenu, () => TelefonSayfa(PhoneScreen.Home));
            telMenuKaydir = TelKaydirici(telMenu);
            telMenuY = new Yazici(this, telMenuKaydir.contentContainer);

            // Alt sayfalar
            telAlt = U.Gecirgen(telEkran, "tel-sayfa", "tel-liste-sayfa", "tel-alt-sayfa");
            TelUstSatir(telAlt, () => TelefonSayfa(phoneScreen == PhoneScreen.PrevTask ? PhoneScreen.Home : PhoneScreen.Menu));
            telAltBaslik = U.Kalin(telAlt, "", "tel-sayfa-baslik");
            telAltKaydir = TelKaydirici(telAlt);
            telAltY = new Yazici(this, telAltKaydir.contentContainer);

            // Durum çubuğu (saat, ada, sinyal, pil) ve alttaki çizgi her ekranın üstünde
            var dc = U.Gecirgen(telEkran, "tel-durum-cubugu");
            telSaat = U.Kalin(dc, "", "tel-saat");
            U.Gecirgen(dc, "tel-ada");
            var sinyal = U.Gecirgen(dc, "tel-sinyal");
            for (int i = 0; i < 4; i++)
            {
                var b = U.Gecirgen(sinyal, "tel-sinyal-cubuk");
                b.style.height = 3f + i * 2.5f;
                if (i == 3) b.style.opacity = 0.35f;
            }
            telPil = U.Gecirgen(dc, "tel-pil");
            telPilDolu = U.Gecirgen(telPil, "tel-pil-dolu");
            U.Gecirgen(dc, "tel-pil-uc");
            U.Gecirgen(telEkran, "tel-ev-cizgi");
            U.Goster(telKok, false);
        }

        void TelTus(bool sol, float ust, float boy)
        {
            var t = U.Gecirgen(telKok, "tel-tus");
            if (sol) t.style.left = -3f;
            else t.style.right = -3f;
            t.style.top = ust;
            t.style.height = boy;
        }

        static VisualElement TelYuvarlak(VisualElement ust, TelSimgeTur tur, Action tik, string sinif)
        {
            var d = U.Tikla(U.El(ust, "tel-yuvarlak", sinif), tik);
            d.Add(new TelSimge(tur, 20f));
            return d;
        }

        void TelUstSatir(VisualElement ust, Action geri)
        {
            var s = U.Gecirgen(ust, "satir", "tel-ust-satir");
            TelYuvarlak(s, TelSimgeTur.Geri, geri, "kucuk");
            U.Gecirgen(s, "bosluk");
            TelYuvarlak(s, TelSimgeTur.Kapat, TelefonKapat, "kucuk");
        }

        void TelefonKapat() => popupCourier = null;

        static ScrollView TelKaydirici(VisualElement ust)
        {
            var k = new ScrollView(ScrollViewMode.Vertical);
            k.AddToClassList("kaydir");
            k.AddToClassList("tel-kaydir");
            k.horizontalScrollerVisibility = ScrollerVisibility.Hidden;
            k.verticalScrollerVisibility = ScrollerVisibility.Hidden;   // gerçek telefondaki gibi çubuk yok; tekerlekle kayar
            ust.Add(k);
            return k;
        }

        // ====================================================================== yenileme

        /// <summary>Her karede: kayma, harita ve durum çubuğu. İçerik 8 Hz'de ya da tıklanınca.</summary>
        void UiTelefonYenile(bool agir)
        {
            // Telefon her görünümde koyu: satır içi renkler (U.Okunur, U.Soluk...) klasik paletten okunsun
            bool acik = U.Acik;
            U.Acik = false;
            try { UiTelefonYenileIc(agir); }
            finally { U.Acik = acik; }
        }

        void UiTelefonYenileIc(bool agir)
        {
            var c = popupCourier;
            if (c != null && (CourierManager.I == null || !CourierManager.I.Couriers.Contains(c))) { popupCourier = null; c = null; }
            if (c == null)
            {
                phoneAnim = 0f;
                phoneAnimFor = null;   // yeniden açınca ana ekrandan başlar
                U.Goster(telKok, false);
                return;
            }
            if (phoneAnimFor != c)
            {
                phoneAnimFor = c;
                phoneScreen = PhoneScreen.Home;
                phoneTaskTab = 0;
                phoneOfflineEdit = false;
                phoneConfirmCancel = -1;
                supportOpen = -1;
                telKaydirSifirla = true;
                telKirli = true;
                if (phoneAnim > 0.5f) phoneAnim = 0.85f;
            }
            U.Goster(telKok, true);

            // Sağdan kayarak gelir
            phoneAnim = Mathf.MoveTowards(phoneAnim, 1f, Time.unscaledDeltaTime * 4f);
            float kayma = (1f - Mathf.SmoothStep(0f, 1f, phoneAnim)) * (TelGenislik + 40f);
            telKok.style.right = SagKartKenar - kayma;
            float sh = UiEkranYuksekligi;
            float h = Mathf.Clamp(sh - TopBar - 70f, 460f, 720f);
            // v2 (u116): durum panelinin üstünde biter (panel kaymasın); çok alçak ekranda en az V2TelEnAz
            if (HudV2 && !v2TelSigmaz) h = Mathf.Max(V2TelEnAz, Mathf.Min(h, v2SagKartAlt - SagKartUst));
            if (telKok.style.top != SagKartUst) telKok.style.top = SagKartUst;
            if (Mathf.Abs(h - telSonYukseklik) > 0.5f)
            {
                telSonYukseklik = h;
                telKok.style.height = h;
                // Harita ekranın ~%46'sı, panel altında (ekran = telefon − 20 px çerçeve)
                float mapH = (h - 20f) * 0.46f;
                telHarita.style.height = mapH + 30f;
                telSheet.style.top = mapH;
            }

            // Durum çubuğu
            var clock = GameClock.I;
            if (clock != null) U.Metin(telSaat, $"{clock.Hour:00}:{clock.Minute:00}");
            float pil = c.Has(EquipmentKind.Powerbank) ? 0.95f : Mathf.Clamp(1f - c.onlineMinutesToday / 720f, 0.08f, 1f);
            telPilDolu.style.width = Length.Percent(pil * 100f);
            U.Zemin(telPilDolu, pil < 0.2f ? PRed : Color.white);

            bool ana = phoneScreen == PhoneScreen.Home;
            bool menu = phoneScreen == PhoneScreen.Menu;
            U.Goster(telAna, ana);
            U.Goster(telMenu, menu);
            U.Goster(telAlt, !ana && !menu);
            if (ana)
            {
                telHarita.c = c;
                telHarita.Guncelle();
            }

            if (!agir && !telKirli) return;
            telKirli = false;
            if (telKaydirSifirla)
            {
                telKaydirSifirla = false;
                telAnaKaydir.scrollOffset = Vector2.zero;
                telMenuKaydir.scrollOffset = Vector2.zero;
                telAltKaydir.scrollOffset = Vector2.zero;
            }
            if (ana) TelAnaEkran(c);
            else if (menu) TelMenuEkran(c);
            else TelAltSayfa(c);
        }

        // ====================================================================== ana ekran

        void TelAnaEkran(Courier c)
        {
            U.Goster(telZilNokta, c.inboxText.Count > 0);
            bool teklif = c.lastOffer != null && Time.unscaledTime - c.lastOfferRealTime < 4f;
            bool gorev = !teklif && c.CarryingList.Count + c.ToPickList.Count > 0;
            var y = telAnaY;
            y.Basla();
            if (teklif) HomeOffer(y, c);
            else if (gorev) HomeTaskApp(y, c);
            else HomeIdle(y, c);
            y.Bosluk(8);
            y.Bitir();
            // Gerçek uygulamadaki gibi altta sabit büyük hap (kurye durumu)
            U.Goster(telDurumHap, gorev);
            if (gorev) telDurumHap.Ayarla(TaskStatusText(c), PAccent, true);
        }

        void HomeOffer(Yazici y, Courier c)
        {
            var o = c.lastOffer;
            y.Yazi(Ft(c.lastOfferPay), "tel-dev");
            y.Yazi(Dil.L("Teslimatın tamamı için tahmini kazanç"), "tel-soluk");
            TelCizgi(y);
            y.Yazi(Dil.L("<b>Teslim alınacak yer</b>"));
            y.Yazi($"{o.shop.Name} | {Addresses.StreetOf(o.shop.door)}", "tel-vurgu", PAccent);
            y.KutularBasla();
            y.Kutu(Dil.L("Rota mesafesi"), GameData.KmText(o.distance));
            float est = c.EstimateMinutes(o);
            y.Kutu(Dil.L("Tahmini"), Dil.F("{0:0} – {1:0} dk", Mathf.Max(1f, est * 0.8f), est * 1.25f + 2f));
            y.KutularBitir();
            if (o.cashPay)
            {
                TelCizgi(y);
                y.KutularBasla();
                y.Kutu(Dil.L("Nakit sipariş"), o.CashChange > 0 ? Dil.F("{0} para üstü", Ft(o.CashChange)) : Dil.L("Para üstü gerekmiyor"));
                y.KutularBitir();
            }
            if (o.weightKg >= 8f)
            {
                TelCizgi(y);
                y.KutularBasla();
                y.Kutu(Dil.L("Ağır sipariş"), GameData.KgText(o.weightKg));
                y.KutularBitir();
            }
            y.Bosluk(10);
            TelHapYaz(y, c.lastOfferAccepted ? Dil.L("Kabul etti") : Dil.L("Reddetti"), c.lastOfferAccepted ? PAccent : PRed, false);
            if (!c.lastOfferAccepted && !string.IsNullOrEmpty(c.lastOfferReason))
                y.Yazi(Dil.F("Neden: {0}", c.lastOfferReason), "tel-soluk");
        }

        static string[] _YogunlukBaslik_d; static int _YogunlukBaslik_s;   // u165: dil metni: oyun başında kurulur (Dil.Kur)
        static string[] YogunlukBaslik => Dil.Kur(ref _YogunlukBaslik_d, ref _YogunlukBaslik_s, () => new string[] { Dil.L("Normalden sakin"), Dil.L("Normal yoğunluk"), Dil.L("Çok yoğun") });
        static string[] _YogunlukAd_d; static int _YogunlukAd_s;   // u165: dil metni: oyun başında kurulur (Dil.Kur)
        static string[] YogunlukAd => Dil.Kur(ref _YogunlukAd_d, ref _YogunlukAd_s, () => new string[] { Dil.L("Düşük"), Dil.L("Normal"), Dil.L("Yüksek") });

        void HomeIdle(Yazici y, Courier c)
        {
            if (c.IsOnline)
            {
                int level = DemandLevel();
                y.Yazi(YogunlukBaslik[level], "tel-dev");
                y.Ozel("yogunluk", () => new TelYogunluk()).Ayarla(level, YogunlukAd[level]);
            }
            else
            {
                y.Yazi(CityMap.DistrictOf(Vector2Int.RoundToInt(c.Position)), "tel-dev");
                y.Yazi(c.StateName, "tel-soluk");
            }
            y.Bosluk(8);
            TelBoostYaz(y);
            y.Bosluk(10);
            TelHapYaz(y, c.IsOnline ? Dil.L("Çevrimiçi · sipariş bekliyor") : Dil.L("Çevrimdışı"), c.IsOnline ? PAccent : new Color(0.62f, 0.58f, 0.53f), true);
            y.Yazi(c.OccupationStatus, "tel-soluk");
        }

        static int DemandLevel()
        {
            var om = OrderManager.I;
            if (om != null && om.IsBusy) return 2;
            float sum = 0f; int n = 0;
            var clock = GameClock.I;
            foreach (var s in CityMap.I.Shops)
                if (s.contracted) { sum += OrderManager.DemandCurve(s.def, clock.Hour, clock.IsWeekend); n++; }
            float avg = n > 0 ? sum / n : 0f;
            return avg < 0.7f ? 0 : avg < 1.3f ? 1 : 2;
        }

        static float EtaMinutes(Courier c)
        {
            var path = c.PathList;
            if (path == null || path.Count == 0) return 0f;
            float tiles = 0f;
            Vector2 prev = c.Position;
            for (int i = c.PathIndex; i < path.Count; i++) { tiles += Vector2.Distance(prev, path[i]); prev = path[i]; }
            return tiles / Mathf.Max(0.05f, c.Speed);
        }

        /// <summary>Aktif ya da sıradaki boost kartı; tıklayınca Ekstra kazan.</summary>
        void TelBoostYaz(Yazici y)
        {
            var camp = CampaignManager.I;
            var active = camp.ActiveWindow;
            float wb = camp.WeatherBoostPercent;
            string text;
            if (active != null && active.percent >= wb) text = $"+%{active.percent * 100f:0} · {active.TimeText}";
            else if (wb > 0f) text = Dil.F("+%{0:0} kötü hava boostu · şimdi", wb * 100f);
            else
            {
                BoostWindow next = null;
                foreach (var w in camp.TodayWindows())
                    if (w.startHour > GameClock.I.Hour && (next == null || w.startHour < next.startHour)) next = w;
                text = next != null ? Dil.F("+%{0:0} · {1:00}:00'dan itibaren", next.percent * 100f, next.startHour) : Dil.L("Bugün başka boost yok");
            }
            var b = y.Ozel("boost", () => new TelBoost());
            b.tik = () => TelefonSayfa(PhoneScreen.Earn);
            b.Ayarla(text);
        }

        // ---------- ortak küçük parçalar ----------

        static void TelCizgi(Yazici y) => y.Ozel("tel-cizgi", () => U.Gecirgen(null, "tel-cizgi"));

        static void TelBaslik(Yazici y, string t)
        {
            y.Bosluk(8);
            y.Yazi(t, "tel-baslik");
        }

        static void TelHapYaz(Yazici y, string metin, Color zemin, bool ok) => y.Ozel("hap", () => new TelHap()).Ayarla(metin, zemin, ok);

        /// <summary>Liste satırı: solda ad, sağda değer, altında ince çizgi.</summary>
        static void PRow(Yazici y, string k, string v, Color? vc = null) => y.KV(k, v, vc);

        /// <summary>Uygulama düğmesi (yuvarlak köşeli, renkli).</summary>
        static void TelDugme(Yazici y, string metin, Action tik, Color zemin, Color yazi, bool etkin = true, string ek = null)
            => y.Dugme(metin, tik, etkin, "tel-dg" + (ek != null ? " " + ek : ""), zemin, yazi);

        /// <summary>Şirket renginde yazı bağlantısı ("Destekle iletişime geç", "Çevir").</summary>
        static void TelBaglanti(Yazici y, string metin, Action tik, string ek = null)
            => y.Dugme(metin, tik, true, "tel-baglanti" + (ek != null ? " " + ek : ""), new Color(0, 0, 0, 0), PAccent);

        /// <summary>Sipariş kartı: durum etiketi, ürünler, adres, kat, nakit, kalan süre.</summary>
        void OrderCard(Yazici y, Order o, Courier c, bool inBag, float now)
        {
            bool currentOne = c.CurrentOrder == o;
            string where = inBag ? (currentOne ? Dil.L("TESLİM EDİLİYOR") : Dil.L("ÇANTADA")) : (currentOne ? Dil.L("DÜKKANA GİDİYOR") : Dil.L("ALINACAK"));
            Color tagC = inBag ? (currentOne ? PAccent : PGreen) : (currentOne ? new Color(1f, 0.75f, 0.3f) : PDim);
            y.Ozel("siparis-bas", () => new TelBaslikEtiket()).Ayarla($"#{o.id} {o.shop.Name}", where, tagC);
            y.Yazi(Dil.F("{0} ürün · {1} — {2}", o.ItemCount, GameData.KgText(o.weightKg), o.ItemsText), "tel-soluk");
            y.Yazi($"{o.customerName} · {o.AddressText}", "tel-soluk");
            y.Yazi(o.BuildingText, "tel-soluk", o.UsesStairs && o.floor >= 4 ? new Color(1f, 0.7f, 0.35f) : (Color?)null);
            if (o.cashPay) y.Yazi(Dil.F("Nakit: {0} · müşteri {1} verecek · para üstü {2}", Ft(o.CashAmount), Ft(o.cashGiven), Ft(o.CashChange)), "tel-soluk", new Color(1f, 0.7f, 0.35f));
            if (!string.IsNullOrEmpty(o.customerNote)) y.Yazi($"\"{o.customerNote}\"", "tel-soluk tel-italik");
            float left = o.deadlineAt - now;
            y.Ozel("siparis-alt", () => new TelIkili()).Ayarla(left >= 0 ? Dil.F("{0:0} dk kaldı", left) : Dil.F("{0:0} dk gecikmede", -left),
                                                               left >= 0 ? (Color?)null : PRed, Ft(o.courierPay + o.boostPay));
            TelCizgi(y);
        }

        // ====================================================================== menü

        void TelMenuEkran(Courier c)
        {
            var y = telMenuY;
            y.Basla();
            var p = y.Ozel("profil", () => new TelProfil());
            p.tik = () => TelefonSayfa(PhoneScreen.Profile);
            p.Ayarla(c.courierName, c.IsOnline);
            MenuRow(y, "T", Dil.L("Teslimat ayarları"), c.V.name + " · " + c.VehiclesText, PhoneScreen.Profile);
            MenuRow(y, "A", Dil.L("Analizler"), Dil.F("Bu hafta {0} teslimat", c.weekDeliveries), PhoneScreen.Insights);
            MenuRow(y, "F", Dil.L("Finans"), Dil.F("Hesabında {0}", Ft(c.balance)), PhoneScreen.Finance);
            MenuRow(y, "İ", Dil.L("İstatistikler"), Dil.F("Bugün {0} teslimat", c.deliveriesToday), PhoneScreen.Stats);
            MenuRow(y, "E", Dil.L("Ekstra kazan"), Dil.L("Boostlar ve hedefler"), PhoneScreen.Earn);
            MenuRow(y, "S", Dil.L("Sigorta ve haklar"), c.insured ? Dil.L("Sigortalı") : Dil.L("Sigortası yok"), PhoneScreen.Insurance);
            MenuRow(y, "G", Dil.L("Gelen kutusu"), Dil.F("{0} mesaj", c.inboxText.Count), PhoneScreen.Inbox);
            MenuRow(y, "D", Dil.L("Destek"), Dil.L("Sık sorulanlar"), PhoneScreen.Support);
            y.Bosluk(6);
            y.Yazi(Dil.F("Kurye uygulaması · {0}", CompanyProfile.Name), "tel-soluk");
            y.Bitir();
        }

        void MenuRow(Yazici y, string icon, string title, string sub, PhoneScreen target)
        {
            var r = y.Ozel("menu-satir", () => new TelMenuSatir());
            r.tik = () => TelefonSayfa(target);
            r.Ayarla(icon, title, sub);
        }

        // ====================================================================== alt sayfalar

        void TelAltSayfa(Courier c)
        {
            string title;
            switch (phoneScreen)
            {
                case PhoneScreen.Stats: title = Dil.L("İstatistiklerin"); break;
                case PhoneScreen.Earn: title = Dil.L("Ekstra kazan"); break;
                case PhoneScreen.Insights: title = Dil.L("Analizler"); break;
                case PhoneScreen.Finance: title = Dil.L("Finans"); break;
                case PhoneScreen.Insurance: title = Dil.L("Sigorta ve haklar"); break;
                case PhoneScreen.Profile: title = Dil.L("Profil"); break;
                case PhoneScreen.Inbox: title = Dil.L("Gelen kutusu"); break;
                case PhoneScreen.PrevTask: title = Dil.L("Önceki görev"); break;
                default: title = Dil.L("Nasıl yardımcı olabiliriz?"); break;
            }
            U.Metin(telAltBaslik, title);
            var y = telAltY;
            y.Basla();
            switch (phoneScreen)
            {
                case PhoneScreen.Stats: PageStats(y, c); break;
                case PhoneScreen.Earn: PageEarn(y, c); break;
                case PhoneScreen.Insights: PageInsights(y, c); break;
                case PhoneScreen.Finance: PageFinance(y, c); break;
                case PhoneScreen.Insurance: PageInsurance(y, c); break;
                case PhoneScreen.Profile: PageProfile(y, c); break;
                case PhoneScreen.Inbox: PageInbox(y, c); break;
                case PhoneScreen.PrevTask: PagePrevTask(y, c); break;
                default: PageSupport(y, c); break;
            }
            y.Bosluk(10);
            y.Bitir();
        }

        // ---------- İstatistikler ----------
        static string[] _IstatistikSekmeleri_d; static int _IstatistikSekmeleri_s;   // u165: dil metni: oyun başında kurulur (Dil.Kur)
        static string[] IstatistikSekmeleri => Dil.Kur(ref _IstatistikSekmeleri_d, ref _IstatistikSekmeleri_s, () => new string[] { Dil.L("Bugün"), Dil.L("Hafta"), Dil.L("Ay") });

        void PageStats(Yazici y, Courier c)
        {
            var seg = y.Ozel("segment", () => new TelSegment());
            seg.sec = i => { statsTab = i; telKirli = true; };
            seg.Ayarla(IstatistikSekmeleri, statsTab);
            y.Bosluk(10);
            var clock = GameClock.I;
            string when = statsTab == 0 ? clock.DateOf(clock.Day) : statsTab == 1 ? Dil.L("Bu hafta (Pazartesi'den beri)") : clock.MonthName;
            y.Yazi($"<b>{when}</b>");
            y.Bosluk(4);
            int del = statsTab == 0 ? c.deliveriesToday : statsTab == 1 ? c.weekDeliveries : c.monthDeliveries;
            float km = statsTab == 0 ? c.kmToday : statsTab == 1 ? c.kmWeek : c.kmMonth;
            long earn = statsTab == 0 ? c.earnedToday : statsTab == 1 ? c.earnedWeek : c.earnedMonth;
            PRow(y, Dil.L("Tamamlanan teslimat"), del.ToString());
            PRow(y, Dil.L("Görevde ve dışında mesafe"), $"{km:0.#} km");
            PRow(y, Dil.L("Kazanç (tahmini)"), earn > 0 ? Ft(earn) : "—");
            if (statsTab == 0) PRow(y, Dil.L("Çevrimiçi süre"), Dil.F("{0:0.0} saat", c.onlineMinutesToday / 60f));
            PRow(y, Dil.L("Toplam teslimat"), c.deliveries.ToString());
        }

        // ---------- Ekstra kazan ----------
        void PageEarn(Yazici y, Courier c)
        {
            var camp = CampaignManager.I;
            var clock = GameClock.I;
            y.Yazi("<b>Aktif</b>");
            var active = camp.ActiveWindow;
            float wb = camp.WeatherBoostPercent;
            var kart = y.Ozel("boost-buyuk", () => new TelBoostBuyuk());
            if (active != null && active.percent >= wb) kart.Ayarla(true, Dil.L("Şimdi · Boost"), $"+%{active.percent * 100f:0}", active.TimeText);
            else if (wb > 0f) kart.Ayarla(true, Dil.F("Şimdi · {0}", WeatherSystem.I.Name), $"+%{wb * 100f:0}", Dil.L("Kötü hava boostu"));
            else kart.Ayarla(false, null, null, null);

            TelBaslik(y, Dil.L("Daha sonra"));
            int shown = 0;
            foreach (var w in camp.TodayWindows())
            {
                if (w.startHour <= clock.Hour) continue;
                y.Yazi(Dil.F("<b>Bugün · +%{0:0}</b>", w.percent * 100f), "tel-deger");
                y.Yazi(w.TimeText, "tel-soluk");
                TelCizgi(y);
                shown++;
            }
            if (shown == 0) y.Yazi(Dil.L("Bugün başka boost yok."), "tel-soluk");
            y.Yazi(Dil.L("Yarının boostları gece yarısı açıklanır."), "tel-soluk");

            if (camp.weeklyChallenge || camp.monthlyChallenge) TelBaslik(y, Dil.L("Hedefler"));
            if (camp.weeklyChallenge) y.Ozel("hedef", () => new TelHedef()).Ayarla(Dil.F("Haftalık · {0}", Ft(camp.weeklyReward)), c.weekDeliveries, camp.weeklyTarget, c.weeklyRewardClaimed);
            if (camp.monthlyChallenge) y.Ozel("hedef", () => new TelHedef()).Ayarla(Dil.F("Aylık · {0}", Ft(camp.monthlyReward)), c.monthDeliveries, camp.monthlyTarget, c.monthlyRewardClaimed);
        }

        // ---------- Analizler ----------
        void PageInsights(Yazici y, Courier c)
        {
            y.Yazi(Dil.F("Merhaba {0}! Bu haftan böyle gidiyor. Müşterileri mutlu ettiğin için teşekkürler!", c.courierName.Split(' ')[0]));
            y.Yazi(Dil.L("Veriler anlık güncellenir"), "tel-soluk");
            TelBaslik(y, Dil.L("Tamamlanan teslimat"));
            y.Ozel("buyuk-sayi", () => new TelBuyukSayi()).Ayarla(c.weekDeliveries);
            int need = c.lastWeekDeliveries - c.weekDeliveries + 1;
            y.Bosluk(4);
            y.Yazi(need > 0 ? Dil.F("Geçen haftayı geçmek için {0} teslimat daha!", need) : Dil.L("Geçen haftanın teslimat sayısını geçtin!"));

            TelBaslik(y, Dil.L("Kabul edilen görevler"));
            float acc = c.offersSeenWeek > 0 ? c.offersAcceptedWeek / (float)c.offersSeenWeek : 0f;
            y.Ozel("gosterge", () => new TelGosterge()).Ayarla(acc, Dil.F("{0}/{1} teklif", c.offersAcceptedWeek, c.offersSeenWeek), PAccent);
            if (c.offersSeenWeek > 0 && acc < 0.5f) y.Yazi(Dil.L("Dikkat: birçok kazanç fırsatını kaçırıyor gibi görünüyorsun!"), null, new Color(1f, 0.7f, 0.4f));

            TelBaslik(y, Dil.L("Görev tamamlama oranı"));
            int started = c.monthDeliveries + c.pickupCancelsThisMonth;
            float comp = started > 0 ? c.monthDeliveries / (float)started : 1f;
            y.Ozel("gosterge", () => new TelGosterge()).Ayarla(comp, Dil.F("bu ay {0}/{1} iptal", c.pickupCancelsThisMonth, Courier.MaxPickupCancels), PAccent);
        }

        // ---------- Finans ----------
        void PageFinance(Yazici y, Courier c)
        {
            y.Yazi(Ft(c.balance), "tel-dev");
            y.Yazi(Dil.F("Hesabında · sıradaki kesim {0}", EconomyManager.I.NextCutText), "tel-soluk");
            TelBaslik(y, Dil.L("Ödemeler"));
            bool anyP = false;
            foreach (var p in EconomyManager.I.Payouts)
                if (p.courier == c) { PRow(y, p.early ? Dil.L("Yatacak (erken)") : Dil.L("Yatacak"), $"{Ft(p.amount)} · {GameClock.I.DateOf(p.payDay)}"); anyP = true; }
            if (!anyP) PRow(y, Dil.L("Yatacak"), "—");
            PRow(y, Dil.L("Bugüne kadar yatan"), Ft(c.receivedTotal));
            PRow(y, Dil.L("Erken ödeme"), c.earlyPayouts > 0 ? Dil.F("{0} kez · {1}", c.earlyPayouts, Ft(c.earlyPayoutTotal)) : "—");
            TelBaslik(y, Dil.L("Nakit"));
            if (Sade.NakitBorcu)
            {
                PRow(y, Dil.L("Üzerindeki nakit"), $"{Ft(c.cashHeld)} / {Ft(Courier.CashLimit)}", c.cashHeld >= Courier.CashLimit * 0.7f ? PRed : (Color?)null);
                if (c.cashBlocked) y.Yazi(Dil.L("Hesabın kilitli: nakit borcunu kapatana kadar sipariş alamazsın."), null, PRed);
                PRow(y, Dil.L("Keep cash ile kapatılabilir"), Ft(Math.Min(c.cashHeld, c.KeepCashCapacity)));
            }
            PRow(y, Dil.L("Nakit teslimat"), Dil.F("{0} paket", c.cashOrders));
            PRow(y, Dil.L("Müşterilerden alınan"), Ft(c.cashTakenTotal));
            PRow(y, Dil.L("Keep cash ile mahsup"), Ft(c.keepCashTotal));
            PRow(y, Dil.L("Offload ile ödenen"), Ft(c.offloadTotal));
            TelBaslik(y, Dil.L("Toplam"));
            PRow(y, Dil.L("Toplam kazanç"), Ft(c.totalEarned));
            PRow(y, Dil.L("Bahşişler"), Ft(c.tipsTotal));
            PRow(y, Dil.L("Araç birikimi"), Ft(c.savings));
        }

        // ---------- Sigorta ----------
        void PageInsurance(Yazici y, Courier c)
        {
            y.Ozel("sigorta", () => new TelSigortaResim()).Ayarla(c.insured);
            y.Bosluk(6);
            y.Yazi(c.insured ? Dil.L("Kaza sigortan aktif") : Dil.L("Kaza sigortan yok"), "tel-baslik tel-orta");
            var eco = EconomyManager.I;
            y.Yazi(c.insured
                ? (c.insuredViaCompany
                    ? Dil.F("Sigortan {0}'ın anlaşmalı sigortacısı {1} üzerinden. Primini sen ödüyorsun (haftalık {2}). Kazada masrafları sigorta karşılar ve daha kısa sürede işe dönersin.", CompanyProfile.Name, eco.Plan.name, Ft(c.CurrentPremium))
                    : Dil.F("Sigortanı dışarıdan kendin yaptırdın (haftalık {0}). Kazada masrafları sigorta karşılar ve daha kısa sürede işe dönersin.", Ft(c.CurrentPremium)))
                : (eco.HasInsurancePartner
                    ? Dil.F("Serbest kuryesin, sigorta zorunlu değil. İstersen {0} ile haftalık {1} karşılığında sigortalanabilirsin. Sigortasız kazada masrafları kendin ödersin.", eco.Plan.name, Ft(eco.Plan.premium))
                    : Dil.L("Serbest kurye olarak sigortanı kendin yaptırırsın. Sigortasız kazada masrafları kendin ödersin ve daha uzun süre çalışamazsın.")),
                "tel-orta");
            y.Bosluk(8);
            PRow(y, Dil.L("Sigortacı"), c.insured ? (c.insuredViaCompany ? eco.Plan.name : Dil.L("Dışarıdan")) : "—");
            PRow(y, Dil.L("Haftalık prim"), Ft(c.insured ? c.CurrentPremium : (eco.HasInsurancePartner ? eco.Plan.premium : Courier.InsurancePremium)));
            PRow(y, Dil.L("Bugüne kadar ödenen"), Ft(c.insurancePaid));
            PRow(y, Dil.L("Kask"), c.Has(EquipmentKind.Kask) ? Dil.L("Var") : Dil.L("Yok"), c.Has(EquipmentKind.Kask) ? (Color?)null : PRed);
        }

        // ---------- Profil ----------
        void PageProfile(Yazici y, Courier c)
        {
            TelBaslik(y, Dil.L("Kişisel bilgiler"));
            ProfField(y, Dil.L("Ad soyad"), c.courierName);
            ProfField(y, Dil.L("Kurye ID"), c.courierId > 0 ? c.courierId.ToString() : "—");
            ProfField(y, Dil.L("Meslek"), c.OccupationName);
            ProfField(y, Dil.L("Tecrübe"), Dil.F("Seviye {0} · {1} teslimat", c.level, c.deliveries));

            TelBaslik(y, Dil.L("Araçlar"));
            ProfField(y, Dil.L("Kullandığı"), c.V.name);
            ProfField(y, Dil.L("Sahip olduğu"), c.VehiclesText);
            if (c.dreamVehicle != c.vehicle) ProfField(y, Dil.L("Hayalindeki araç"), Dil.F("{0} · birikim {1}", GameData.Vehicle(c.dreamVehicle).name, Ft(c.savings)));

            TelBaslik(y, Dil.L("Ekipman"));
            var clock = GameClock.I;
            if (c.depositPaidTotal > 0 || c.depositOwed > 0)
                ProfField(y, Dil.L("Depozito"), Dil.F("{0} kesildi", Ft(c.depositPaidTotal)) + (c.depositOwed > 0 ? Dil.F(", {0} kesilecek", Ft(c.depositOwed)) : "") +
                                         (c.depositDay > 0 ? Dil.F(" (ilk kesinti {0})", clock.DateOf(c.depositDay)) : ""));
            foreach (var k in c.equipment)
            {
                string n = GameData.Equip(k).name;
                int i = c.gearNames.IndexOf(n);
                ProfField(y, n, i >= 0 ? Dil.F("{0} tarihinde teslim alındı", clock.DateOf(c.gearDays[i])) : Dil.L("Teslim alındı"));
            }
            if (c.equipment.Count == 0) y.Yazi(Dil.L("Ekipmanı yok."), "tel-soluk");
        }

        static void ProfField(Yazici y, string k, string v)
        {
            y.Yazi(v, "tel-satir");
            y.Yazi(k, "tel-soluk");
            y.Bosluk(6);
        }

        // ---------- Gelen kutusu ----------
        void PageInbox(Yazici y, Courier c)
        {
            if (c.inboxText.Count == 0) { y.Yazi(Dil.L("Henüz mesaj yok."), "tel-soluk"); return; }
            for (int i = 0; i < c.inboxText.Count; i++)
            {
                string zaman = i < c.inboxWhen.Count ? c.inboxWhen[i] : "";
                string baslik = i < c.inboxBaslik.Count ? c.inboxBaslik[i] : "";
                string gorsel = i < c.inboxGorsel.Count ? c.inboxGorsel[i] : "";
                if (baslik.Length > 0 || gorsel.Length > 0)
                {
                    // u101 platform duyurusu: üstte maskot çizimi, başlık, metin (gerçek kurye uygulamasının bildirim kartı gibi)
                    var kart = y.Ozel("duyuru", () => new TelDuyuru());
                    kart.Ayarla(PlatformDuyurulari.Gorsel(gorsel), baslik, c.inboxText[i], zaman);
                    continue;
                }
                y.Yazi($"<b>{c.inboxText[i]}</b>");
                y.Yazi(zaman, "tel-soluk");
                TelCizgi(y);
            }
        }

        // ---------- Destek ----------
        void PageSupport(Yazici y, Courier c)
        {
            y.Yazi(Dil.L("Merhaba! Konunu seç."), "tel-soluk");
            TelBaslik(y, Dil.L("Konular"));
            string why;
            if (c.cashBlocked) why = Dil.L("Hesabın nakit borcu yüzünden kilitli. Keep cash ya da offload ile kapatınca tekrar sipariş alırsın.");
            else if (!c.IsOnline) why = Dil.F("Şu an çevrimdışısın ({0}).", c.StateName);
            else if (c.RejectChance > 0.2f) why = Dil.F("Moralin düşük ya da yorgunsun; tekliflerin yaklaşık %{0:0}'ini reddediyorsun.", c.RejectChance * 100f);
            else if (DemandLevel() == 0) why = Dil.L("Şu an sipariş yoğunluğu düşük. Boost saatlerinde ve öğle/akşam yoğunluğunda daha çok teklif gelir.");
            else why = Dil.L("Yakındaki kuryeler teklifleri senden önce alıyor olabilir. Dükkanlara yakın beklemek işe yarar.");
            SupportTopic(y, 0, Dil.L("Bir süredir sipariş gelmiyor, neden?"), why);
            SupportTopic(y, 1, Dil.L("Nakit siparişler"), Sade.NakitBorcu
                ? Dil.F("Müşteriden aldığın nakit şirkete borcundur. Üzerinde en fazla {0} olabilir. Ay sonuna kadar keep cash (hesabının en fazla %80'iyle mahsup) ya da offload (kartla ödeme) ile kapatmalısın, yoksa hesabın kilitlenir.", Ft(Courier.CashLimit))
                : Dil.L("Müşteriden aldığın nakit şirketindir; gün sonunda uygulama üzerinden şirkete aktarılır. Para üstünü doğru vermeye dikkat et."));
            SupportTopic(y, 2, Dil.L("Ödemeler"), Dil.L("Kazancın hesabında birikir. Ayın 15'i ve son günü kesilir, 1–2 iş günü içinde yatar. İstersen hesabının %80'ini erken çekebilirsin (2–3 iş günü)."));
            SupportTopic(y, 3, Dil.L("Ekipman"), Sade.Depozito
                ? Dil.L("İhtiyacın olan ekipmanı (termal çanta, mont, yağmurluk, kask…) ofisten depozitoyla alırsın; bedeli kazancından kesilir. Ayrılırken ekipmanı iade edersen depozitonun tamamı geri ödenir, etmezsen şirkette kalır.")
                : Dil.L("İhtiyacın olan ekipmanı (termal çanta, mont, yağmurluk, kask…) ofisten ücretsiz alırsın. Ekipman şirketindir: ayrılırken iade etmelisin."));
            SupportTopic(y, 4, Dil.L("Sözleşme ve çalışma"), Dil.L("Serbest kuryesin: ne zaman çevrimiçi olacağına sen karar verirsin. Aracını ve sigortanı kendin karşılarsın. Teklifleri reddedebilirsin; dükkanda sıra varsa ayda en fazla 10 kez teslim almayı iptal edebilirsin."));
            SupportTopic(y, 5, Dil.L("Kat ve teslimat"), Dil.L("Adrese varınca binaya girip kata çıkarsın. Asansörlü binada bekleme + kat başı kısa süre, asansörsüz binada her kat merdivenle; ağır paketlerde daha uzun sürer ve yorar."));
        }

        void SupportTopic(Yazici y, int id, string title, string body)
        {
            var k = y.Ozel("konu", () => new TelKonu());
            k.tik = () => { supportOpen = supportOpen == id ? -1 : id; telKirli = true; };
            k.Ayarla(title, supportOpen == id);
            if (supportOpen != id) return;
            y.Bosluk(4);
            y.Yazi(body);
            y.Bosluk(8);
        }
    }
}
