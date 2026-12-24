using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Bina kartı (UI Toolkit; eski IMGUI DrawInfoPopup yerine): haritada binaya veya dükkana tıklayınca sağda açılır,
    /// pencere katmanında (katPencere), kurye telefonuyla aynı yerde (ikisi birlikte açılmaz).
    ///  • Üstte renkli simge, ad ve alt yazı (dükkan: tür · sözleşme · açık/kapalı; bina: bölge türü · semt), sağda kapat.
    ///  • Dükkan / market: adres, dört sayı kutusu (bekleyen, yolda, bu ay, toplam), dükkanın ayrıntısı ve sözleşme işlemleri
    ///    (Dükkanlar penceresiyle ortak: UiDukkanAyrinti), menü / ürünler (aç-kapa), şu anki siparişler.
    ///    Kendi marketin: kısa özet ve "Market penceresini aç".
    ///  • Müşteri binası: kat / asansör / blok / daire, kilitli bölge ve merdiven uyarısı, aktif siparişler, son 6 sipariş.
    /// Seçim mantığı (PickBuilding, HandleInfoClick, haritadaki işaret) MapInfo.cs'te.
    /// </summary>
    public partial class GameUI
    {
        VisualElement binaKok, binaUst, binaRenk, binaSimge, binaSimge3d;
        Label binaAd, binaAlt, binaHapAcik, binaHapSoz;
        VisualElement binaHaplar;
        ScrollView binaKaydir;
        Yazici binaY;
        bool binaKirli = true, binaKaydirSifirla;
        readonly List<Order> binaListe = new List<Order>();

        /// <summary>Dükkanın kartını açar (uyarılardan; haritada tıklamak HandleInfoClick ile).</summary>
        void DukkanKartiAc(Shop s)
        {
            popupCourier = null;
            infoShop = s;
            infoTile = s.tile;
            infoBuilding = false;
            binaKaydirSifirla = true;
            binaKirli = true;
        }

        /// <summary>Müşteri binasının kartını açar (test modu).</summary>
        void BinaKartiAc(Vector2Int t)
        {
            popupCourier = null;
            infoShop = null;
            infoTile = t;
            infoBuilding = true;
            binaKaydirSifirla = true;
            binaKirli = true;
        }

        void UiBinaKartiKur()
        {
            binaKok = U.El(katPencere, "bina-kart");
            binaKok.style.width = BinaGenislik;
            binaKok.style.right = SagKartKenar;
            binaKok.style.top = TopBar + 14f;
            binaKok.RegisterCallback<PointerUpEvent>(_ => binaKirli = true, TrickleDown.TrickleDown);

            var ust = binaUst = U.Gecirgen(binaKok, "bina-ust");
            binaSimge3d = V2Simge(ust, "bina_apartman", "bina-3d", "v2-yalniz");   // HUD v2 (u113): bina türünün 3B simgesi
            binaRenk = U.Gecirgen(ust, "bina-simge-kutu", "v2-gizli");
            binaSimge = U.Simge(binaRenk, Icons.Kind.Shops, Color.white, 20f);
            var yazi = U.Gecirgen(ust, "esnek");
            yazi.style.marginLeft = 10f;
            binaAd = U.Kalin(yazi, "", "bina-ad", "tek-satir");
            binaAlt = U.Yazi(yazi, "", "kucuk", "soluk", "tek-satir", "bina-alt");
            // HUD v2 (u114): dükkânda açık/kapalı ve sözleşme durumu haplarda
            binaHaplar = U.Gecirgen(yazi, "satir", "bina-haplar", "v2-yalniz");
            binaHapAcik = U.Kalin(binaHaplar, "", "bina-hap");
            binaHapSoz = U.Kalin(binaHaplar, "", "bina-hap");
            var kapat = U.Tikla(U.El(ust, "simge-dugme"), CloseInfo);
            binaKapatSimge = U.Simge(kapat, Icons.Kind.Close, U.Soluk, 12f);
            Ipucu(kapat, Dil.L("Kapat (Esc)"));
            U.Gecirgen(binaKok, "pencere-cizgi");

            binaKaydir = new ScrollView(ScrollViewMode.Vertical);
            binaKaydir.AddToClassList("kaydir");
            binaKaydir.AddToClassList("bina-govde");
            binaKaydir.horizontalScrollerVisibility = ScrollerVisibility.Hidden;
            binaKok.Add(binaKaydir);
            binaY = new Yazici(this, binaKaydir.contentContainer);
            binaY.KutuSutun = 2;   // dar kart: kutular 2'şerli satırlar (sarılan satır üst üste biniyordu)
            U.Goster(binaKok, false);
        }

        void UiBinaKartiYenile(bool agir)
        {
            // Canlı bakkal: kartı açık dükkânın çatısı kalkar (World/BakkalCanli)
            BakkalCanli.SeciliDukkan = InfoOpen ? infoShop : null;
            // Canlı atölye binası (World/DukkanCanli): dükkânla ya da (dükkânsız binada) kareyle seçilir
            DukkanCanli.SeciliDukkan = InfoOpen ? infoShop : null;
            DukkanCanli.SeciliKareVar = InfoOpen && infoShop == null && infoBuilding;
            DukkanCanli.SeciliKare = infoTile;
            UiIceriCikYenile();
            bool gor = InfoOpen && CityMap.I != null && OrderManager.I != null && GameClock.I != null;
            U.Goster(binaKok, gor);
            if (!gor) { binaKirli = true; return; }
            // Kart içeriği kadar uzar, en fazla 600 (ekran küçükse daha az); fazlası kayar
            float maxH = Mathf.Max(240f, Mathf.Min(600f, UiEkranYuksekligi - TopBar - 150f));
            // v2 (u116): kart durum panelinin üstünde biter, fazlası içeride kayar (panel kaymaz)
            if (HudV2) maxH = Mathf.Max(200f, Mathf.Min(600f, v2SagKartAlt - (TopBar + 14f)));
            KaydirmaYuksekligi(binaKaydir, 18f, maxH - binaUst.layout.height - 1f);
            if (!agir && !binaKirli) return;
            binaKirli = false;
            if (binaKaydirSifirla)
            {
                binaKaydirSifirla = false;
                binaKaydir.scrollOffset = Vector2.zero;
            }

            var map = CityMap.I;
            var om = OrderManager.I;
            float now = GameClock.I.TotalMinutes;

            // Başlık
            Color renk;
            if (infoShop != null)
            {
                var s = infoShop;
                string kind = s.def.isMarket ? Dil.L("Market") : s.def.hotFood ? Dil.L("Restoran") : Dil.L("Kafe");
                string status = !map.IsUnlocked(s.tile) ? Dil.L("Kilitli bölge") : s.exclusive ? Dil.L("Münhasır") : s.contracted ? Dil.L("Sözleşmeli") : Dil.L("Sözleşmesiz");
                renk = s.def.color;
                U.SimgeAyarla(binaSimge, s.def.isMarket ? Icons.Kind.Orders : Icons.Kind.Shops, renk.grayscale > 0.7f ? new Color(0.1f, 0.1f, 0.12f) : Color.white);
                V2Resim(binaSimge3d, s.def.isMarket ? "siparisler" : "isletme");
                U.Sinif(binaAlt, "bina-semt", false);
                bool ozel = s.mutfak || s.isletme || s.kargo || s.own;
                U.Goster(binaHaplar, HudV2 && !ozel);
                if (HudV2 && !ozel)
                {
                    bool acik = ShopHours.IsOpen(s.def);
                    U.Metin(binaHapAcik, acik ? Dil.L("● Açık") : Dil.L("● Kapalı"));
                    if (U.Toon) U.Zemin(binaHapAcik, acik ? U.A(U.Iyi, 0.2f) : U.Ton(0.1f));   // toon: lacivert kartta saydam tonlu hap
                    else U.Zemin(binaHapAcik, acik ? new Color32(224, 245, 229, 255) : new Color32(236, 232, 224, 255));
                    U.Renk(binaHapAcik, acik ? V2Yesil : V2Soluk);
                    U.Metin(binaHapSoz, status);
                    bool soz = s.contracted || s.exclusive;
                    if (U.Toon) U.Zemin(binaHapSoz, !map.IsUnlocked(s.tile) ? U.Ton(0.1f) : soz ? new Color(0.35f, 0.6f, 1f, 0.28f) : U.A(U.Uyari, 0.22f));
                    else U.Zemin(binaHapSoz, !map.IsUnlocked(s.tile) ? new Color32(236, 232, 224, 255) : soz ? new Color32(220, 235, 255, 255) : new Color32(255, 243, 210, 255));
                    U.Renk(binaHapSoz, V2Murekkep);
                }
                U.Metin(binaAd, s.mutfak ? Dil.L("Sanal mutfak") : s.isletme ? s.Name : s.kargo ? KargoAnlasmasi.DepoAdi : s.own && DarkStore.I != null ? DarkStore.StoreName : s.Name);
                U.Metin(binaAlt, s.mutfak ? Dil.L("Senin mutfağın · sadece uygulamada satılan markalar, komisyonsuz") :
                                 s.isletme ? Dil.L("İş ortağın · işletme teslimatı (komisyonsuz, paket başı ücret)") :
                                 s.kargo ? Dil.L("Senin kargo deponun · paket dağıtımı") : s.own ? Dil.L("Senin marketin · komisyonsuz") : $"{kind} · {status} · {(ShopHours.IsOpen(s.def) ? Dil.L("Açık") : Dil.L("Kapalı"))}");
                if (HudV2 && !ozel) U.Metin(binaAlt, $"{kind} · {CityMap.DistrictOf(s.tile)}");   // v2: durum haplarda
            }
            else
            {
                var z = CityMap.ZoneOf(infoTile);
                renk = CityMap.RoofColor(z, infoTile.x, infoTile.y);
                U.SimgeAyarla(binaSimge, Icons.Kind.Shops, renk.grayscale > 0.7f ? new Color(0.1f, 0.1f, 0.12f) : Color.white);
                V2Resim(binaSimge3d, V2BinaSimgesi(z));
                U.Goster(binaHaplar, false);
                bool garaj = infoTile == map.HQTile;      // u411
                if (garaj) V2Resim(binaSimge3d, "sirket");
                U.Metin(binaAd, garaj ? CompanyProfile.Name : AddressOf(infoTile));
                U.Metin(binaAlt, garaj ? $"{Dil.L("Merkez")} · {CityMap.DistrictOf(infoTile)}" : $"{CityMap.ZoneName(z)} · {CityMap.DistrictOf(infoTile)}");
                U.Sinif(binaAlt, "bina-semt", HudV2);   // v2: semt hap içinde
            }
            U.Zemin(binaRenk, renk);

            var y = binaY;
            y.Basla();
            if (infoShop != null) BinaDukkan(y, infoShop, om, now);
            else if (infoTile == map.HQTile) BinaGaraj(y);
            else BinaMusteri(y, infoTile, map, om, now);
            y.Bitir();
        }

        /// <summary>u411: şirketin garajının kartı.</summary>
        void BinaGaraj(Yazici y)
        {
            y.Kucuk(Dil.F("Adres: {0} · {1}", AddressOf(infoTile), CityMap.DistrictOf(infoTile)));
            var om = OrderManager.I;
            y.KutularBasla();
            y.Kutu(Dil.L("Kuryeler"), CourierManager.I != null ? CourierManager.I.Couriers.Count.ToString() : "0");
            y.Kutu(Dil.L("Bekleyen"), om.Pending.Count.ToString(), null, om.Pending.Count > 0 ? U.Uyari : (Color?)null);
            y.Kutu(Dil.L("Yolda"), om.Active.Count.ToString());
            y.KutularBitir();
        }

        void BinaMutfak(Yazici y)
        {
            var sm = SanalMutfak.I;
            if (sm == null || !sm.IsOpen) return;
            y.Kucuk(Dil.F("Aynı mutfakta {0} marka pişiyor; ayrıntılar İşletme > Mutfak'ta.", sm.Acik.Count));
            foreach (var m in sm.Acik)
                y.KV(m.T.ad, Dil.F("menü {0}/3 · popülerlik {1:0.00} · bugün {2} sipariş", m.menu, m.populerlik, m.bugunSiparis));
            y.KutularBasla();
            y.Kutu(Dil.L("Bugün"), Dil.F("{0} sipariş", sm.bugunSiparis), Ft(sm.bugunSatis));
            y.Kutu(Dil.L("Dün net"), Ft(sm.dunSatis - sm.dunMalzeme - sm.dunGider), Dil.L("satış − malzeme − gider"));
            y.KutularBitir();
        }

        void BinaIsletme(Yazici y, Shop s)
        {
            var it = IsletmeTeslimati.I;
            var o = it != null ? it.OrtakBul(s) : null;
            if (o == null) return;
            y.Kucuk(Dil.F("{0} müşterilerine gidecek paketleri senin kuryelerinle gönderiyor: 09:00–20:00 arası, en çok 10–11 ve 14–17 saatlerinde. ", o.Ad) +
                    Dil.F("Paket başı {0} (3 km), 90 dk içinde teslim edilmeli.", GameData.Ft(IsletmeTeslimati.Ucret(15))));
            Color mc = Color.Lerp(new Color(0.9f, 0.3f, 0.3f), new Color(0.3f, 0.85f, 0.4f), o.memnuniyet / 100f);
            y.Cubuk(Dil.L("Memnuniyet"), o.memnuniyet / 100f, mc, $"{o.memnuniyet:0}/100");
            if (o.Kusgun) y.Uyari(Dil.F("Küs: {0} tarihine kadar paket göndermiyor.", GameClock.I.DateOf(o.kusBitis)));
            y.KutularBasla();
            y.Kutu(Dil.L("Bugün"), Dil.F("{0} teslim", o.bugunTeslim), o.bugunGec > 0 ? Dil.F("{0} geç", o.bugunGec) : null);
            y.Kutu(Dil.L("Teslim edilemeyen"), o.bugunKacan.ToString(), Dil.L("bugün"), o.bugunKacan > 0 ? U.Uyari : (Color?)null);
            y.Kutu(Dil.L("Bütün ortaklar · dün"), Dil.F("{0} paket", it.dunTeslim), GameData.Ft(it.dunGelir));
            y.Kutu(Dil.L("Toplam"), Dil.F("{0} paket", it.toplamTeslim), GameData.Ft(it.toplamGelir));
            y.KutularBitir();
        }

        void BinaKargo(Yazici y)
        {
            var k = KargoAnlasmasi.I;
            if (k == null) return;
            y.Kucuk(Dil.L("İş günlerinde 09:00–16:00 arası paketler dağıtıma çıkar, 19:00'a kadar teslim edilmeli (cumartesi yarısı, pazar yok). ") +
                    Dil.F("Paket başı {0} (3 km); dağıtılamayan paket için {1} ceza.", GameData.Ft(KargoAnlasmasi.Ucret(15)), GameData.Ft(KargoAnlasmasi.Ceza)));
            y.KutularBasla();
            y.Kutu(Dil.L("Bugün"), $"{k.bugunTeslim}/{k.BugunPlan}", Dil.F("çıkan {0}", k.BugunCikan));
            y.Kutu(Dil.L("Dün"), Dil.F("{0} teslim", k.dunTeslim), k.dunKacan > 0 ? Dil.F("{0} kaçtı", k.dunKacan) : Dil.L("kaçan yok"), null, null, k.dunKacan > 0 ? U.Uyari : (Color?)null);
            y.Kutu(Dil.L("Dünkü gelir"), GameData.Ft(k.dunGelir), k.dunCeza > 0 ? Dil.F("ceza −{0}", GameData.Ft(k.dunCeza)) : null);
            y.Kutu(Dil.L("Toplam"), Dil.F("{0} paket", k.toplamTeslim), GameData.Ft(k.toplamGelir));
            y.KutularBitir();
        }

        void BinaDukkan(Yazici y, Shop s, OrderManager om, float now)
        {
            y.Kucuk(Dil.F("Adres: {0} · {1}", AddressOf(s.tile), CityMap.DistrictOf(s.tile)));
            if (s.contracted && SicakYemek.DukkanOrani(s) >= SicakYemek.DukkanEsik) y.Uyari(SicakYemek.DukkanSatiri(s));   // u171
            // u128: sözleşmesiz (ya da kilitli bölgedeki) dükkanda anlaşma en üstte. Eskiden sayı kutularının, bakkal ve canlı dükkan
            // kartının altındaydı; içi canlı dükkanlarda (DukkanCanli) kart erken bittiği için "Sözleşme imzala" hiç görünmüyordu.
            bool sozlesmeUstte = !s.contracted && !s.own && !s.mutfak && !s.isletme && !s.kargo;
            if (sozlesmeUstte)
            {
                y.Bolum(CityMap.I.IsUnlocked(s.tile) ? Dil.L("Bu dükkanla anlaşman yok") : Dil.L("Kilitli bölgede"));
                UiDukkanAyrinti(y, s, RivalCompany.I);
            }
            int waiting = 0, onWay = 0;
            foreach (var o in om.Pending) if (o.shop == s) waiting++;
            foreach (var o in om.Active) if (o.shop == s) onWay++;
            y.KutularBasla();
            y.Kutu(Dil.L("Bekleyen"), waiting.ToString(), null, waiting > 0 ? U.Uyari : (Color?)null);
            y.Kutu(Dil.L("Yolda"), onWay.ToString());
            y.Kutu(Dil.L("Bu ay"), s.monthOrders.ToString());
            y.Kutu(Dil.L("Toplam"), s.ordersTotal.ToString());
            y.KutularBitir();
            BakkalKarti(y, s);
            if (BakkalCanli.Iceride != null && BakkalCanli.Iceride == BakkalCanli.Bul(s)) return;   // içerideyken kart kısa kalır
            if (DukkanKarti(y, DukkanCanli.Bul(s))) return;

            if (s.mutfak) BinaMutfak(y);
            else if (s.isletme) BinaIsletme(y, s);
            else if (s.kargo) BinaKargo(y);
            else if (s.own) BinaKendiMarket(y);
            else if (!sozlesmeUstte) UiDukkanAyrinti(y, s, RivalCompany.I);

            // Menü / ürünler
            var menu = Menus.Of(s.Name);
            if (menu.Length > 0)
            {
                y.Bosluk(4);
                y.Dugme(showMenu ? Dil.F("Menüyü gizle ({0} ürün)", menu.Length) : Dil.F("Menüyü göster ({0} ürün)", menu.Length), () => showMenu = !showMenu, true, "kucuk-dg");
                if (showMenu)
                {
                    y.KartBasla();
                    char last = ' ';
                    foreach (var it in menu)
                    {
                        if (!s.def.isMarket && it.cat != last)
                        {
                            last = it.cat;
                            y.Yazi(CategoryName(it.cat, s.def.isMarket), "yz-baslik");
                        }
                        y.Tablo(new[] { it.name, Ft(it.price) });
                    }
                    y.KartBitir();
                }
            }

            // Bu dükkanın şu anki siparişleri
            binaListe.Clear();
            foreach (var o in om.Pending) if (o.shop == s) binaListe.Add(o);
            foreach (var o in om.Active) if (o.shop == s) binaListe.Add(o);
            if (binaListe.Count > 0)
            {
                y.Bolum(Dil.F("Şu anki siparişler ({0})", binaListe.Count));
                foreach (var o in binaListe) BinaSiparis(y, o, now, true);
            }
        }

        /// <summary>Kendi marketine tıklayınca: kısa özet ve Market penceresi.</summary>
        void BinaKendiMarket(Yazici y)
        {
            var ds = DarkStore.I;
            if (ds == null || !ds.IsOpen) return;
            y.Kucuk(Dil.F("Kendi deponun marketi · {0} · komisyon yok, brüt marj ~%{1:0}", DarkStore.SizeNames[ds.size], DarkStore.Margin * 100f));
            y.Kucuk($"{ShopHours.StatusText(ds.shop.def)} · {ShopHours.HoursText(ds.shop.def)}");
            y.Kucuk(Dil.F("Stok {0} / {1} · bugün {2} sipariş, brüt kâr {3}", Ft(ds.TotalStock), Ft(ds.Capacity), ds.ordersToday, Ft(ds.profitToday)));
            y.Dugme(Dil.L("Market penceresini aç"), () => { CloseInfo(); OpenTab(Tab.Market); }, true, "vurgu");
        }

        void BinaMusteri(Yazici y, Vector2Int t, CityMap map, OrderManager om, float now)
        {
            int floors = Addresses.Floors(t);
            string lift = Addresses.HasElevator(t) ? Dil.L("asansörlü") : Dil.L("asansörsüz (merdiven)");
            string blocks = Addresses.Blocks(t) > 1 ? Dil.F(" · {0} blok (A, B)", Addresses.Blocks(t)) : "";
            if (HudV2)
            {
                // v2 (u113): bina bilgisi kutularda
                y.KutularBasla();
                y.Kutu(Dil.L("Kat"), floors.ToString(), Addresses.Blocks(t) > 1 ? Dil.F("{0} blok", Addresses.Blocks(t)) : Dil.L("tek blok"));
                y.Kutu(Dil.L("Asansör"), Addresses.HasElevator(t) ? Dil.L("Var") : Dil.L("Yok"), Addresses.HasElevator(t) ? Dil.L("hızlı teslim") : Dil.L("merdivenle"),
                       null, null, Addresses.HasElevator(t) ? (Color?)null : V2KirmiziYazi);
                y.Kutu(Dil.L("Katta daire"), Addresses.FlatsPerFloor(t).ToString(), Dil.F("toplam {0}", floors * Addresses.FlatsPerFloor(t) * Mathf.Max(1, Addresses.Blocks(t))));
                y.KutularBitir();
            }
            else y.Kucuk(Dil.F("{0} katlı bina · {1}{2} · katta {3} daire", floors, lift, blocks, Addresses.FlatsPerFloor(t)));
            if (DukkanKarti(y, DukkanCanli.Bul(t))) return;   // içerideyken kart kısa kalır
            if (!map.IsUnlocked(t)) y.Uyari(Dil.L("Bu bina kilitli bölgede: bölge açılınca buradan sipariş gelir."));
            if (floors >= 5 && !Addresses.HasElevator(t)) y.Uyari(Dil.L("Merdivenle çıkılır: teslimat uzun sürer."));

            binaListe.Clear();
            foreach (var o in om.Pending) if (o.customerTile == t) binaListe.Add(o);
            foreach (var o in om.Active) if (o.customerTile == t) binaListe.Add(o);
            if (HudV2)
            {
                y.Bolum(binaListe.Count > 0 ? Dil.F("Aktif siparişler ({0})", binaListe.Count) : Dil.L("Aktif siparişler"));
                if (binaListe.Count == 0) y.Kucuk(Dil.L("Şu an bu binadan sipariş yok. Yeni bir sipariş gelince burada görünür."));
            }
            else y.Bolum(binaListe.Count > 0 ? Dil.F("Aktif siparişler ({0})", binaListe.Count) : Dil.L("Aktif sipariş yok"));
            foreach (var o in binaListe) BinaSiparis(y, o, now, false);

            int n = 0;
            foreach (var o in om.History)
            {
                if (o.customerTile != t) continue;
                if (n++ == 0) y.Bolum(Dil.L("Son siparişler"));
                y.KartBasla();
                y.Yazi($"<b>#{o.id} {o.shop.Name}</b> · {o.customerName}");
                y.Kucuk(o.ItemsText);
                if (o.status == OrderStatus.Teslim)
                    y.Kucuk(Dil.F("Teslim · {0:0.0}★", o.rating) + (o.tip > 0 ? Dil.F(" · bahşiş {0}", Ft(o.tip)) : "") + (o.deliveredCold ? " · " + SicakYemek.Etiket(o) : ""));
                else y.Uyari(Dil.L("İptal"));
                y.KartBitir();
                if (n >= 6) break;
            }
        }

        /// <summary>HUD v2: bina kartındaki 3B simge bölge türüne göre (apartman, bahçeli ev, iş yeri).</summary>
        static string V2BinaSimgesi(Zone z)
        {
            switch (z)
            {
                case Zone.Houses: case Zone.Country: return "bina_ev";
                case Zone.Mall: case Zone.Campus: case Zone.Warehouse: case Zone.Plaza: case Zone.Mixed: return "bina_ofis";
                default: return "bina_apartman";
            }
        }

        /// <summary>Sipariş satırı: numara ve kim, ürünler · ağırlık · mesafe, durum ve kalan süre (5 dk altı turuncu).</summary>
        void BinaSiparis(Yazici y, Order o, float now, bool showCustomer)
        {
            y.KartBasla();
            string who = showCustomer ? $"{o.customerName} · {o.AddressText}" : $"{o.shop.Name} · {o.customerName}";
            y.Yazi($"<b>#{o.id}</b> {who}");
            y.Kucuk(Dil.F("{0} · {1} · {2:0.0} km", o.ItemsText, GameData.KgText(o.weightKg), o.DistanceKm) + (o.cashPay ? Dil.L(" · nakit") : ""));
            if (!showCustomer) y.Kucuk(o.BuildingText);
            float left = o.deadlineAt - now;
            string time = left >= 0 ? Dil.F("{0:0} dk kaldı", left) : Dil.F("{0:0} dk gecikti", -left);
            if (left < 5f) y.Uyari($"{StatusText(o)} · {time}");
            else y.Kucuk($"{StatusText(o)} · {time}");
            y.KartBitir();
        }
    }
}
