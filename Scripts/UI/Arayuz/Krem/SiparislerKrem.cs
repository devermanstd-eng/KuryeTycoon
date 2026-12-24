using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Krem arayüz: Siparişler (Ornek 1). Başlıkta Bekleyen · Yolda · Biten; sağ üstte Kurallar.
    ///  • Bekleyen: solda liste (satırda süre, dükkan, en önemli etiket, en iyi kuryenin kârı ve "Ata"), sağda seçilinin ayrıntısı.
    ///    Altta otomatik dağıtım: kilitliyken ilerleme çubuğu, açılınca anahtar. Kurumsal teklifler listenin üstünde.
    ///  • Yolda: paket taşıyan kuryeler. Biten: bugün kaybedilen / toplu teslimat ve son teslimatlar.
    /// Hesaplar eski pencereyle (UiSiparisler.cs) aynı. Ortak parçalar: KremBilesen.cs. Stil: Krem/SiparislerKrem.uss.
    /// </summary>
    public partial class GameUI
    {
        /// <summary>null: pencere henüz hazır değil, eski sınıf (UiSiparisler) görünür.</summary>
        static UiSekme SiparislerKremKur() => new SiparislerKrem();

        class SiparislerKrem : KremSekme
        {
            int sayfa;
            K.SekmelerP sekmeler;
            readonly VisualElement[] sayfalar = new VisualElement[3];
            ScrollView[] kaydirlar;

            // Bekleyen
            K.UyariP uyari;
            ScrollView kurumsalKap;
            U.Liste<int, KurumsalSiparisler.Teklif, KurumsalSatir> kurumsal;
            K.Sanal<Order, Order, Satir> liste;
            VisualElement bosKutu, otoKilit, otoAcik, detay, detayBos;
            K.CubukP otoCubuk;
            Label otoSayi;
            K.AnahtarP otoAnahtar;
            Order secili;
            bool hepsi;   // sağda bütün uygun kuryeler
            readonly List<Courier> uygunlar = new List<Courier>();
            readonly List<Courier> gosterilen = new List<Courier>();

            // sağ panel
            VisualElement dDukkan, dEtiketler;
            Label dAd, dAdres, dSure, dUygun;
            K.SayiP dGelir, dMesafe;
            U.Liste<Courier, Courier, KuryeSatiri> kuryeler;
            Button dHepsi, dUrun, dUcret, dAdresDg;
            string etiketImza = "";

            // Yolda, Biten
            K.Sanal<Courier, Courier, YoldaSatiri> yolda;
            K.Sanal<Order, Order, SonSatir> son;
            VisualElement yoldaBos, sonBos;
            K.SayiSimgeP robot;
            K.SayiP kayip, toplu, teslim;
            readonly List<Courier> yoldakiler = new List<Courier>();

            class Satir { public K.SatirP s; public Order o; public Label sure, etiket, kar, yok; public VisualElement dukkan; public K.PortreP yuz; public Button ata; public Courier enIyi; }
            class KuryeSatiri { public VisualElement kok, arac; public K.PortreP yuz; public Label ad, alt, kar; public Button ata; public Courier c; public string ipucu; }
            class KurumsalSatir { public K.SatirP s; public Label durum; public Button kabul, red; public KurumsalSiparisler.Teklif t; }
            class YoldaSatiri { public K.SatirP s; public K.PortreP yuz; public VisualElement dukkan; public Label nereye, yuk, sure; public Courier c; }
            class SonSatir { public K.SatirP s; public VisualElement dukkan; public Label etiket, puan, kar; public VisualElement yildiz; public Order o; }

            public override ScrollView AnaKaydir => kaydirlar[sayfa];

            protected override void Kur()
            {
                sekmeler = BasSekmeler(new[] { Dil.L("Bekleyen"), Dil.L("Yolda"), Dil.L("Biten") }, () => sayfa, v => { sayfa = v; Yenile(); });
                K.KurallarDugmesi(Sag(), Kurallar);
                for (int i = 0; i < 3; i++) sayfalar[i] = K.Kolon(kok, "k-govde");
                kaydirlar = new ScrollView[3];
                BekleyenKur(sayfalar[0]);
                YoldaKur(sayfalar[1]);
                BitenKur(sayfalar[2]);
            }

            // ------------------------------------------------------------------ Bekleyen

            void BekleyenKur(VisualElement ust)
            {
                var (sol, sag) = K.IkiBolme(ust);
                uyari = K.UyariSeridi(sol);

                kurumsalKap = K.Kaydir(sol);
                kurumsalKap.AddToClassList("ks-kurumsal");
                kurumsal = new U.Liste<int, KurumsalSiparisler.Teklif, KurumsalSatir>(kurumsalKap.contentContainer, t => t.no, KurumsalKur, r => r.s.kok, KurumsalYenile);

                kaydirlar[0] = K.Kaydir(sol);
                liste = new K.Sanal<Order, Order, Satir>(kaydirlar[0], 73f, o => o, SatirKur, s => s.s.kok, SatirYenile);
                bosKutu = K.BosDurum(sol, "canta", Dil.L("Bekleyen sipariş yok.")).kok;
                bosYazi = K.Yazi(bosKutu, "", "k-soluk", "k-sar", "ks-bos-yazi");
                bosDg = K.Dugme(bosKutu, "", () => bosTik?.Invoke(), "k-byk", "ks-bos-dg");

                // Otomatik dağıtım
                otoKilit = K.Kart(sol, "k-serit", "soluk", "ks-oto");
                K.Simge(otoKilit, "kilit", 26f, "k-serit-simge");
                K.Yazi(otoKilit, Dil.L("Otomatik dağıtım"), "k-tek");
                otoCubuk = K.Cubuk(otoKilit, "k-serit-cubuk");
                otoSayi = K.Yazi(otoKilit, "", "k-sabit");
                ui.Ipucu(otoKilit, () => Dil.L("Elle atama: her siparişi bir kuryeye sen ver (satırdaki \"Ata\" en uygun kuryeye, açınca kurye seçip \"Ata\"). ") +
                                         Dil.F("Otomatik atama açılır: {0}.", OrderManager.I.OtoAtamaIlerleme));
                otoAcik = K.Kart(sol, "k-serit", "ks-oto");
                K.Simge(otoAcik, "rota", 26f, "k-serit-simge");
                K.Yazi(otoAcik, Dil.L("Otomatik dağıtım"), "k-tek", "k-esnek");
                otoAnahtar = K.Anahtar(otoAcik, () => OrderManager.I.autoAssign, v => { if (!OrderManager.I.otoAtamaKilitli) OrderManager.I.autoAssign = v; });
                ui.Ipucu(otoAcik, () => UpgradeManager.I.SmartDispatch ? Dil.L("Otomatik atama (dispatcher)")
                                                                       : Dil.L("Basit atama: en yakın kuryeye teklif eder. Akıllı atama Şirket > Geliştirme'de."));
                DetayKur(sag);
            }

            void DetayKur(VisualElement sag)
            {
                // bekleyen yokken: günün özeti
                detayBos = K.Kolon(sag, "ks-bugun");
                K.Yazi(detayBos, Dil.L("Bugün"), "k-orta");
                bTeslim = GunSatiri("tik", Dil.L("teslimat"));
                bGec = GunSatiri("saat", Dil.L("geç kalan"));
                bIptal = GunSatiri("uyari", Dil.L("iptal"));
                detay = K.Kolon(sag, "ks-detay");
                var bas = K.Sira(detay);
                dDukkan = K.Simge(bas, "dukkan", 48f);
                var g = K.Kolon(bas, "k-esnek", "ks-detay-ad");
                dAd = K.Yazi(g, "", "k-orta", "k-tek");
                dAdres = K.Yazi(g, "", "k-soluk", "k-tek");
                dSure = K.Yazi(bas, "", "ks-sure");
                var sayilar = K.Sayilar(detay);
                sayilar.AddToClassList("k-alt-ara");
                dGelir = K.BuyukSayi(sayilar, Dil.L("şirket geliri"));
                dMesafe = K.BuyukSayi(sayilar, Dil.L("mesafe"));
                dEtiketler = U.Gecirgen(detay, "k-etiketler", "ks-etiketler");
                K.Cizgi(detay);
                var kb = K.Sira(detay, "ks-kime");
                K.Yazi(kb, Dil.L("Kime verelim?"), "k-orta", "k-tek", "k-esnek");
                dUygun = K.Yazi(kb, "", "k-soluk", "k-sabit");
                var kap = K.Kolon(detay);
                kuryeler = new U.Liste<Courier, Courier, KuryeSatiri>(kap, c => c, KuryeKur, k => k.kok, KuryeYenile);
                dHepsi = K.Dugme(detay, "", () => { hepsi = !hepsi; Yenile(); }, "ks-hepsi");
                sag = K.Altlik(sag);
                var alt = K.Sira(sag, "ks-detay-alt");
                dUrun = K.Dugme(alt, "", UrunleriAc, "k-esnek");
                dUcret = K.Dugme(alt, Dil.L("Ücret"), UcretiAc, "k-esnek", "k-ara");
                dAdresDg = K.Dugme(alt, Dil.L("Adres"), AdresiAc, "k-esnek", "k-ara");
                detayAlt = alt;
            }

            Label bosYazi;
            Button bosDg;
            System.Action bosTik;
            float bosAni = -10f;

            /// <summary>
            /// Bekleyen yokken listenin yerinde en işe yarar adım: kuryeler yetişiyorsa ve kasanın yettiği sözleşmesiz dükkan varsa onunla
            /// anlaşmak (Haberler'deki "anlaş" kartıyla aynı koşul), yoksa yoldaki siparişler. Para harcatmaz, yalnız pencereyi açar.
            /// </summary>
            void BosAdim()
            {
                if (Time.unscaledTime - bosAni < 1f) return;
                bosAni = Time.unscaledTime;
                var om = OrderManager.I;
                var map = CityMap.I;
                bool dukkan = false;
                if (!om.IsBusy && map != null && TabOpen(Tab.Dukkanlar))
                    foreach (var s in map.Shops)
                    {
                        if (s.own || s.contracted || s.mutfak || s.isletme || s.kargo || !map.IsUnlocked(s.tile) || DukkanSagligi.Kapali(s)) continue;
                        if (GameClock.I.Day < s.resignBlockedUntil || s.def.contractCost > EconomyManager.I.FreeCash) continue;
                        dukkan = true;
                        break;
                    }
                bool yolda = !dukkan && om.Active.Count > 0;
                U.Metin(bosYazi, dukkan ? Dil.L("Daha çok sipariş için yeni bir dükkanla anlaş.") : Dil.L("Yeni sipariş gelince burada görünür."));
                U.Goster(bosDg, dukkan || yolda);
                U.Sinif(bosDg, "k-ana", dukkan);
                if (dukkan) { U.Metin(bosDg, Dil.L("Dükkanla anlaş")); bosTik = () => ui.SekmeyeGit(Tab.Dukkanlar); }
                else if (yolda) { U.Metin(bosDg, Dil.L("Yoldakileri gör")); bosTik = () => { sayfa = 1; Yenile(); }; }
            }

            VisualElement detayAlt;
            Label bTeslim, bGec, bIptal;

            Label GunSatiri(string simge, string ad)
            {
                var s = K.Sira(K.Kart(detayBos, "ks-gun"));
                K.Simge(s, simge, 30f);
                K.Yazi(s, ad, "k-soluk", "k-tek", "k-esnek", "ks-gun-ad");
                return K.Yazi(s, "", "k-buyuk", "k-sabit");
            }

            void GunOzeti()
            {
                int n = EconomyManager.I.Today.deliveries, gec = Mathf.Min(Telemetry.DayLate, n), iptal = OrderManager.I.cancelledToday;
                U.Metin(bTeslim, n.ToString());
                float oran = n > 0 ? gec / (float)n : 0f;
                U.Metin(bGec, n > 0 ? $"%{oran * 100f:0}" : "–");
                K.Ton(bGec, oran >= 0.2f ? "k-kotu" : n > 0 && oran < 0.1f ? "k-iyi" : null);
                U.Metin(bIptal, iptal.ToString());
                K.Ton(bIptal, iptal > 0 ? "k-kotu" : null);
            }

            static float Kalan(Order o, out bool bekletiliyor)
            {
                float now = GameClock.I.TotalMinutes;
                bekletiliyor = o.holdUntil > now;
                if (bekletiliyor) return o.holdUntil - now;
                return Mathf.Max(0f, (o.planli || o.kargo ? o.deadlineAt : o.createdAt + OrderManager.I.pendingTimeout) - now);
            }

            /// <summary>Yuvarlak süre: kırmızı ≤5, sarı ≤10, yeşil; saati beklenen planlı siparişte kâğıt rengi.</summary>
            static void SureYaz(Label l, float dk, bool bekletiliyor)
            {
                string m = Dil.F("{0:0} dk", dk);
                int i = m.IndexOf(' ');
                U.Metin(l, i > 0 ? "<line-height=78%><size=" + (i > 2 ? "16" : "21") + ">" + m.Substring(0, i) + "</size>\n" + m.Substring(i + 1) : m);
                bool az = !bekletiliyor && dk <= 5f;
                U.Sinif(l, "az", az);
                U.Sinif(l, "orta", !bekletiliyor && !az && dk <= 10f);
                U.Sinif(l, "bol", !bekletiliyor && dk > 10f);
            }

            static bool Uygun(Order o, Courier c) => c.CanTakeMore && c.CanCarry(o) && (!o.cashPay || c.CanTakeCash(o.CashAmount));

            static string DukkanAdi(Order o) => (o.ozelTur >= 0 ? OzelSiparisler.Adlar[o.ozelTur] + " · " : "") + o.shop.Name;

            Satir SatirKur()
            {
                var s = new Satir();
                s.s = K.Satir(null, () => { secili = s.o; hepsi = false; Yenile(); });
                s.sure = K.Yazi(s.s.sol, "", "ks-sure");
                s.dukkan = K.Simge(s.s.sol, "dukkan", 42f, "ks-dukkan");
                s.etiket = K.Etiket(s.s.altSira, "");
                s.kar = K.Yazi(s.s.orta, "", "k-orta", "k-iyi");
                s.yuz = K.Portre(s.s.sag, 41f);
                s.ata = K.Dugme(s.s.sag, Dil.L("Ata"), () =>
                {
                    if (s.enIyi == null || !OrderManager.I.Pending.Contains(s.o)) return;
                    OrderManager.I.Assign(s.o, s.enIyi, true);
                    ui.UiSekmeyiYenile();
                }, "k-ara", "ks-ata");
                s.yok = K.Etiket(s.s.sag, "", "kirmizi");
                s.yok.AddToClassList("ks-yok");
                ui.Ipucu(s.yuz.kok, () => s.enIyi != null ? s.enIyi.courierName : null);
                ui.Ipucu(s.ata, () => s.enIyi != null ? Dil.F("Ata: {0}", s.enIyi.ShortName) : null);
                return s;
            }

            /// <summary>Satırdaki tek etiket: en önemlisi. Hepsi sağ panelde (<see cref="Etiketler"/>).</summary>
            static void EnOnemliEtiket(Order o, bool bekletiliyor, out string m, out string ton)
            {
                ton = "mavi";
                if (o.ekspres) { m = Dil.L("Ekspres"); ton = "sari"; }
                else if (o.IsHeavy) { m = Dil.L("Araba gerekir"); ton = "sari"; }
                else if (!GameData.Vehicles[0].Ulasir(o.distance)) { m = Dil.F("uzak: {0}", GameData.MenzilIcinArac(o.distance)); ton = "sari"; }
                else if (o.priceDeclines > 0) { m = Dil.F("{0} red", o.priceDeclines); ton = "kirmizi"; }
                else if (bekletiliyor) m = Dil.L("saati gelince atanır");
                else if (o.planli) m = Dil.L("Planlı");
                else if (o.kargo) m = Dil.L("Kargo");
                else if (o.customerType == CustomerType.Zor) { m = o.CustomerTypeName; ton = "sari"; }
                else if (o.cashPay) m = Dil.L("Nakit");
                else if (o.dolap) m = Dil.L("Dolaba");
                else m = null;
            }

            void SatirYenile(Satir s, Order o)
            {
                s.o = o;
                var eco = EconomyManager.I;
                float kalan = Kalan(o, out bool bekletiliyor);
                SureYaz(s.sure, kalan, bekletiliyor);
                K.SimgeRenk(s.dukkan, o.shop.def.color);
                U.Metin(s.s.ad, DukkanAdi(o));
                U.Metin(s.s.alt, GameData.KmText(o.distance) + "   " + GameData.KgText(o.weightKg));
                EnOnemliEtiket(o, bekletiliyor, out string em, out string et);
                K.EtiketAyarla(s.etiket, em, et);

                Courier best = null;
                int bestP = int.MinValue, eligible = 0, need = eco.RequiredAssignProfit(o);
                foreach (var c in CourierManager.I.Couriers)
                {
                    if (!Uygun(o, c)) continue;
                    eligible++;
                    if (o.rejectedBy.Contains(c)) continue;
                    int p = eco.ProfitIf(o, c);
                    if (p >= need && p > bestP) { bestP = p; best = c; }
                }
                s.enIyi = best;
                U.Goster(s.kar, best != null);
                U.Goster(s.yuz.kok, best != null);
                U.Goster(s.ata, best != null);
                if (best != null)
                {
                    U.Metin(s.kar, (bestP >= 0 ? "+" : "") + Ft(bestP));
                    K.Ton(s.kar, bestP >= 0 ? "k-iyi" : "k-kotu");
                    s.yuz.Ayarla(best);
                }
                K.EtiketAyarla(s.yok, best != null ? null : eligible > 0 ? Dil.L("Kâr eden yok") : o.IsHeavy ? Dil.L("Arabalı kurye yok") : Dil.L("Kurye yok"), "kirmizi");
                bool sec = o == secili;
                s.s.Secili = sec;
                U.Sinif(s.ata, "k-ana", sec);
            }

            KuryeSatiri KuryeKur(Courier c)
            {
                var k = new KuryeSatiri { c = c, kok = K.Kart(null, "ks-kurye") };
                k.yuz = K.Portre(k.kok, 42f);
                var g = K.Kolon(k.kok, "k-esnek", "ks-kurye-ad");
                k.ad = K.Yazi(g, "", "k-orta", "k-tek");
                var a = K.Sira(g);
                k.arac = K.Simge(a, K.AracSimgesi(c.vehicle), 21f);
                k.alt = K.Yazi(a, "", "k-soluk", "k-tek", "ks-kurye-alt");
                k.kar = K.Yazi(k.kok, "", "k-orta", "k-sabit");
                k.ata = K.Dugme(k.kok, Dil.L("Ata"), () =>
                {
                    if (secili == null || !k.ata.enabledSelf || !OrderManager.I.Pending.Contains(secili)) return;
                    OrderManager.I.Assign(secili, k.c, true);
                    ui.UiSekmeyiYenile();
                }, "ks-ata", "k-ara");
                ui.Ipucu(k.kok, () => k.ipucu);
                return k;
            }

            void KuryeYenile(KuryeSatiri k, Courier c)
            {
                k.c = c;
                var eco = EconomyManager.I;
                var o = secili;
                int need = eco.RequiredAssignProfit(o), p = eco.ProfitIf(o, c), pay = eco.CourierPay(c, o.distance);
                int kazanc = pay + CampaignManager.I.BoostAmount(pay);
                bool red = o.rejectedBy.Contains(c), olur = p >= need && !red, begenir = c.LikesOffer(o, kazanc);
                k.yuz.Ayarla(c);
                U.Metin(k.ad, c.ShortName);
                K.SimgeAyarla(k.arac, K.AracSimgesi(c.vehicle));
                U.Metin(k.alt, red ? Dil.L("reddetti") : !begenir && olur ? Dil.L("beğenmeyebilir") : Dil.F("{0:0} dk", c.EstimateMinutes(o)));
                K.Ton(k.alt, red ? "k-kotu" : !begenir && olur ? "k-vur" : "k-soluk");
                U.Metin(k.kar, (p >= 0 ? "+" : "") + Ft(p));
                K.Ton(k.kar, olur ? "k-iyi" : p < 0 ? "k-kotu" : "k-soluk");
                k.ipucu = red ? Dil.F("{0} · reddetti", c.ShortName)
                        : p >= need ? Dil.F("{0} · kurye {1} · kâr +{2}{3}", c.ShortName, Ft(kazanc), Ft(p), begenir ? "" : Dil.L(" · beğenmeyebilir"))
                        : p >= 0 ? Dil.F("{0} · kâr az ({1})", c.ShortName, Ft(p)) : Dil.F("{0} · zarar {1}", c.ShortName, Ft(p));
                if (k.ata.enabledSelf != olur) k.ata.SetEnabled(olur);
                bool ilk = olur && gosterilen.Count > 0 && gosterilen[0] == c;
                U.Sinif(k.kok, "secili", ilk);
                U.Sinif(k.ata, "k-ana", ilk);
            }

            void DetayYenile()
            {
                var o = secili;
                U.Goster(detay, o != null);
                U.Goster(detayAlt, o != null);
                U.Goster(detayBos, o == null);
                if (o == null) { GunOzeti(); return; }
                K.SimgeRenk(dDukkan, o.shop.def.color);
                U.Metin(dAd, DukkanAdi(o));
                U.Metin(dAdres, "#" + o.id + " · " + o.street + " " + o.number);
                float kalan = Kalan(o, out bool bekletiliyor);
                SureYaz(dSure, kalan, bekletiliyor);
                dGelir.Ayarla(Ft(o.CompanyIncome));
                dMesafe.Ayarla(GameData.KmText(o.distance));
                Etiketler(o, bekletiliyor);
                uygunlar.Clear();
                foreach (var c in CourierManager.I.Couriers) if (Uygun(o, c)) uygunlar.Add(c);
                var eco = EconomyManager.I;
                // Teklifi reddeden en sona; kalanlar kâra göre
                uygunlar.Sort((a, b) =>
                {
                    int r = o.rejectedBy.Contains(a).CompareTo(o.rejectedBy.Contains(b));
                    return r != 0 ? r : eco.ProfitIf(o, b).CompareTo(eco.ProfitIf(o, a));
                });
                gosterilen.Clear();
                for (int i = 0; i < uygunlar.Count && (hepsi ? i < 40 : i < 3); i++) gosterilen.Add(uygunlar[i]);
                kuryeler.Esitle(gosterilen);
                U.Metin(dUygun, uygunlar.Count > 0 ? Dil.F("{0} uygun", uygunlar.Count) : o.IsHeavy ? Dil.L("Arabalı kurye yok") : Dil.L("Müsait kurye yok"));
                K.Ton(dUygun, uygunlar.Count > 0 ? "k-soluk" : "k-kotu");
                U.Goster(dHepsi, uygunlar.Count > 3);
                if (uygunlar.Count > 3) U.Metin(dHepsi, hepsi ? Dil.L("Daha az") : Dil.F("+{0} kişi", uygunlar.Count - 3));
                U.Metin(dUrun, Dil.F("{0} ürün", o.ItemCount));
            }

            readonly List<(string m, string ton)> etiketListe = new List<(string, string)>();

            void Etiketler(Order o, bool bekletiliyor)
            {
                float now = GameClock.I.TotalMinutes;
                var l = etiketListe;
                l.Clear();
                if (o.ozelTur >= 0) l.Add((OzelSiparisler.Adlar[o.ozelTur], "sari"));
                if (o.ekspres) l.Add((Dil.F("{0:0} dk sözü: {1:0} dk kaldı", HizmetSeviyeleri.EkspresSoz, Mathf.Max(0f, o.deadlineAt - now)), "sari"));
                if (o.IsHeavy) l.Add((Dil.L("Araba gerekir"), "sari"));
                else if (!GameData.Vehicles[0].Ulasir(o.distance)) l.Add((Dil.F("uzak: {0}", GameData.MenzilIcinArac(o.distance)), "sari"));
                if (bekletiliyor) l.Add((Dil.L("saati gelince atanır"), "mavi"));
                else if (o.planli) l.Add((Dil.L("Planlı"), "mavi"));
                if (o.kargo) l.Add((Dil.L("Kargo"), "mavi"));
                l.Add((GameData.KgText(o.weightKg), "notr"));
                if (o.customerType != CustomerType.Normal) l.Add((o.CustomerTypeName, o.customerType == CustomerType.Zor ? "sari" : "notr"));
                if (o.cashPay) l.Add((Dil.L("Nakit"), "mavi"));
                if (o.dolap) l.Add((Dil.L("Dolaba"), "mavi"));
                if (o.UsesStairs && o.floor >= 4) l.Add((Dil.F("{0}. kat merdiven", o.floor), "sari"));
                if (o.shopQueue) l.Add((Dil.L("Dükkanda sıra"), "kirmizi"));
                if (o.priceDeclines > 0) l.Add((Dil.F("{0} red", o.priceDeclines), "kirmizi"));
                while (dEtiketler.childCount < l.Count) K.Etiket(dEtiketler, "");
                for (int i = 0; i < dEtiketler.childCount; i++)
                    K.EtiketAyarla((Label)dEtiketler[i], i < l.Count ? l[i].m : null, i < l.Count ? l[i].ton : null);
            }

            void UrunleriAc()
            {
                var o = secili;
                if (o == null) return;
                K.Balon(dUrun, k =>
                {
                    K.Yazi(k, Dil.F("{0} ürün", o.ItemCount), "k-orta");
                    K.Yazi(k, o.ItemsText, "k-sar");
                }, 380f);
            }

            void UcretiAc()
            {
                var o = secili;
                if (o == null) return;
                K.Balon(dUcret, k =>
                {
                    K.KV(k, Dil.L("Sepet"), Ft(o.basket));
                    K.KV(k, Dil.L("Komisyon"), Ft(o.commissionIncome));
                    K.KV(k, Dil.L("Teslimat ücreti"), Ft(o.deliveryFee));
                    string dokum = Dil.F("Teslimat ücreti: taban {0} + {1} × {2} = {3}", Ft(o.feeBase), GameData.KmText(o.distance), Ft(EconomyManager.I.feePerKm), Ft(o.feeKm)) +
                                   (o.feeWeather > 0 ? Dil.F(" + kötü hava {0}", Ft(o.feeWeather)) : "") +
                                   (o.feeExtra > 0 ? Dil.F(" + ek {0} (kurye ücretini karşılamak için)", Ft(o.feeExtra)) : "");
                    K.Yazi(k, dokum, "k-soluk", "k-sar");
                    K.Cizgi(k);
                    K.KV(k, Dil.L("Şirketin geliri"), Ft(o.CompanyIncome), "k-iyi");
                    if (o.cashPay) K.Yazi(k, Dil.F("Nakit: müşteri {0} verecek, tutar {1}, para üstü {2}.", Ft(o.cashGiven), Ft(o.CashAmount), Ft(o.CashChange)), "k-vur", "k-sar");
                    if (o.shopQueue) K.Yazi(k, Dil.L("Önceki kurye dükkandaki sıra yüzünden bıraktı."), "k-vur", "k-sar");
                    else if (o.priceDeclines > 0) K.Yazi(k, Dil.L("Kuryeler kazancı beğenmedi: bonus çarpanı ya da boost kabul edilmesini kolaylaştırır."), "k-vur", "k-sar");
                }, 400f);
            }

            void AdresiAc()
            {
                var o = secili;
                if (o == null) return;
                K.Balon(dAdresDg, k =>
                {
                    K.Yazi(k, o.customerName, "k-orta", "k-sar");
                    K.Yazi(k, o.CustomerTypeName, "k-soluk");
                    K.Yazi(k, o.AddressText, "k-sar");
                    K.Yazi(k, o.BuildingText, "k-soluk", "k-sar");
                    if (!string.IsNullOrEmpty(o.customerNote)) K.Yazi(k, Dil.F("Not: \"{0}\"", o.customerNote), "k-sar", "k-alt-ara");
                }, 380f);
            }

            // ------------------------------------------------------------------ kurumsal teklifler

            KurumsalSatir KurumsalKur(KurumsalSiparisler.Teklif t)
            {
                var r = new KurumsalSatir { t = t, s = K.Satir(null) };
                r.s.kok.AddToClassList("mavi");
                r.s.kok.AddToClassList("ks-teklif");
                K.Simge(r.s.sol, "takvim", 36f);
                r.durum = K.Etiket(r.s.altSira, "", "mavi");
                r.kabul = K.Dugme(r.s.sag, Dil.L("Kabul et"), () => { KurumsalSiparisler.I.KabulEt(r.t); ui.UiSekmeyiYenile(); }, "k-ana");
                r.red = K.Dugme(r.s.sag, Dil.L("Reddet"), () => { KurumsalSiparisler.I.Reddet(r.t); ui.UiSekmeyiYenile(); }, "k-ara");
                ui.Ipucu(r.s.govde, () =>
                {
                    int e = KuryeEgitim.Sayi(KuryeEgitim.Tur.Catering);
                    return Dil.F("Teslim {0} · ücret {1} + zamanında prim {2} · {3}", KurumsalSiparisler.SaatYazi(r.t.teslimAt), Ft(r.t.ucret), Ft(r.t.odul), GameData.KgText(r.t.kg)) + "\n" +
                           (e > 0 ? Dil.F("Catering eğitimli kurye: {0} (motor/araba). Zamanında teslim: prim, itibar, dükkan memnuniyeti.", e)
                                  : Dil.L("Catering eğitimli kuryen yok: Ekip > Kuryeler > kart > Eğitim (motorlu ya da arabalı kurye)."));
                });
                return r;
            }

            void KurumsalYenile(KurumsalSatir r, KurumsalSiparisler.Teklif t)
            {
                r.t = t;
                U.Metin(r.s.ad, Dil.F("{0} · {1} kişi", t.ofisAdi, t.kisi));
                U.Metin(r.s.alt, KurumsalSiparisler.SaatYazi(t.teslimAt) + "   " + Ft(t.ucret) + " + " + Ft(t.odul));
                bool karar = !t.kabul && !t.bitti;
                U.Goster(r.kabul, karar);
                U.Goster(r.red, karar);
                string d = t.bitti ? (t.basarili ? Dil.L("Teslim edildi") : t.kabul ? (t.siparis != null && t.siparis.status == OrderStatus.Teslim ? Dil.L("Geç teslim") : Dil.L("Kaçtı")) : Dil.L("Kapandı"))
                         : !t.kabul ? Dil.F("{0}'e kadar", KurumsalSiparisler.SaatYazi(t.sonKabul))
                         : !t.siparisVerildi ? Dil.L("Kabul edildi") : t.siparis != null && t.siparis.courier != null ? Dil.L("Yolda") : Dil.L("Kurye bekliyor");
                K.EtiketAyarla(r.durum, d, t.bitti ? (t.basarili ? "yesil" : "kirmizi") : t.kabul ? "yesil" : "sari");
            }

            static readonly List<KurumsalSiparisler.Teklif> teklifYok = new List<KurumsalSiparisler.Teklif>();

            // ------------------------------------------------------------------ Yolda

            void YoldaKur(VisualElement ust)
            {
                kaydirlar[1] = K.Kaydir(ust);
                yolda = new K.Sanal<Courier, Courier, YoldaSatiri>(kaydirlar[1], 73f, c => c, () =>
                {
                    var y = new YoldaSatiri { s = K.Satir(null) };
                    y.yuz = K.Portre(y.s.sol, 46f);
                    y.dukkan = K.Simge(y.s.orta, "dukkan", 34f);
                    y.nereye = K.Yazi(y.s.orta, "", "k-tek", "ks-nereye");
                    y.yuk = K.Yazi(y.s.orta, "", "k-soluk", "ks-yuk");
                    y.sure = K.Etiket(y.s.orta, "");
                    y.sure.AddToClassList("ks-kalan");
                    K.Dugme(y.s.sag, Dil.L("Telefon"), () => ui.TelefonAc(y.c));
                    return y;
                }, y => y.s.kok, (y, c) =>
                {
                    y.c = c;
                    y.yuz.Ayarla(c);
                    U.Metin(y.s.ad, c.ShortName);
                    var sb = new System.Text.StringBuilder(ShortState(c));
                    if (c.CurrentOrder != null) sb.Append("  #").Append(c.CurrentOrder.id);
                    foreach (var q in c.QueuedOrders) sb.Append(" #").Append(q.id);
                    U.Metin(y.s.alt, sb.ToString());
                    var o = c.CurrentOrder;
                    U.Goster(y.dukkan, o != null);
                    if (o != null) K.SimgeRenk(y.dukkan, o.shop.def.color);
                    U.Metin(y.nereye, o != null ? o.shop.Name : "");
                    U.Metin(y.yuk, Dil.F("{0} / {1} paket", c.OrderCount, c.EffectiveCapacity));
                    float kalan = o != null ? o.deadlineAt - GameClock.I.TotalMinutes : 0f;
                    K.EtiketAyarla(y.sure, o == null ? null : kalan >= 0f ? Dil.F("{0:0} dk kaldı", kalan) : Dil.F("{0:0} dk geç", -kalan), kalan < 0f ? "kirmizi" : kalan <= 5f ? "sari" : "yesil");
                });
                yoldaBos = K.BosDurum(ust, "rota", Dil.L("Şu an yolda kurye yok.")).kok;
                robot = K.SayiSimge(ust, "pil", 22f, "k-soluk", "k-tek");
                robot.kok.AddToClassList("ks-robot");
            }

            // ------------------------------------------------------------------ Biten

            void BitenKur(VisualElement ust)
            {
                var kart = K.Kart(ust, "ks-ozet");
                teslim = K.BuyukSayi(kart, Dil.L("bugün teslim edilen"));
                toplu = K.BuyukSayi(kart, Dil.L("toplu teslimat"));
                kayip = K.BuyukSayi(kart, Dil.L("kaybedilen sipariş"));
                ui.Ipucu(kayip.kok, KayipIpucu);
                kaydirlar[2] = K.Kaydir(ust);
                son = new K.Sanal<Order, Order, SonSatir>(kaydirlar[2], 73f, o => o, () =>
                {
                    var s = new SonSatir { s = K.Satir(null) };
                    s.dukkan = K.Simge(s.s.sol, "dukkan", 42f);
                    s.etiket = K.Etiket(s.s.altSira, "");
                    s.yildiz = K.Simge(s.s.orta, "itibar", 26f);
                    s.puan = K.Yazi(s.s.orta, "", "k-orta", "ks-puan");
                    s.kar = K.Yazi(s.s.sag, "", "k-orta", "k-sag", "ks-kar");
                    ui.Ipucu(s.etiket, () => s.o != null && s.o.deliveredCold ? SicakYemek.Aciklama(s.o) : null);
                    return s;
                }, s => s.s.kok, (s, o) =>
                {
                    s.o = o;
                    K.SimgeRenk(s.dukkan, o.shop.def.color);
                    U.Metin(s.s.ad, DukkanAdi(o));
                    U.Metin(s.s.alt, "#" + o.id + " · " + (o.courier != null ? o.courier.ShortName : o.robot ? Dil.L("robot") : "–") + " · " + GameData.KmText(o.distance));
                    string e = o.keptByCourier ? Dil.L("müşteriye ulaşılamadı") : o.deliveredCold ? SicakYemek.Etiket(o) : o.dolap ? Dil.L("Dolaba") : o.batched ? Dil.L("Toplu") : null;
                    K.EtiketAyarla(s.etiket, e, o.keptByCourier || o.deliveredCold ? "sari" : "mavi");
                    U.Goster(s.yildiz, !o.keptByCourier);
                    U.Metin(s.puan, o.keptByCourier ? Dil.L("puan yok") : o.rating.ToString("0.0", Dil.Kultur));
                    U.Metin(s.kar, (o.Profit >= 0 ? "+" : "") + Ft(o.Profit));
                    K.Ton(s.kar, o.Profit >= 0 ? "k-iyi" : "k-kotu");
                });
                sonBos = K.BosDurum(ust, "canta", Dil.L("Bugün henüz teslimat yok.")).kok;
            }

            static string KayipIpucu()
            {
                var o = OrderManager.I;
                return Dil.F("Yoğunluk yüzünden sipariş vermeyen {0} · vazgeçen müşteri (ücret pahalı) {1} · ", o.busyLostToday, o.lostToday) +
                       Dil.F("iptal {0} (kuryeler reddetti {1}, müşteri gecikmeden vazgeçti {2}) · ", o.cancelledToday, o.cancelledRejectedToday, o.cancelledDelayToday) +
                       Dil.F("dükkan iptal etti {0} · müşteri fikrini değiştirdi {1} · ", o.cancelledShopToday, o.cancelledCustomerToday) +
                       Dil.F("taşıyacak kurye olmadığı için alınamayan {0} · menzile giden kurye olmadığı için kaçan {1} · ", o.heavyLostToday, o.menzilLostToday) +
                       Dil.F("kuryelerin reddettiği teklif {0}.\n", o.rejectedToday) +
                       Dil.L("Yoğunlukta uygulama müşterilere uzun teslimat uyarısı gösterir: sipariş kaybolur, vazgeçenlerin dörtte biri uygulamaya 2 yıldız verir (itibar düşer). Teslimat alanı da daralır: uzak sipariş alınmaz.\n") +
                       Dil.F("Ağırlık: 20 kg'a kadar bisiklet, scooter, motor ve araba; {0:0} kg ve üstü sadece araba.\n", GameData.HeavyKg) +
                       Dil.F("Menzil (tek teslimatta en uzun yol): {0}. Bu mesafeye giden kurye yoksa sipariş kaçar ve itibar biraz düşer.", GameData.MenzilOzeti());
            }

            // ------------------------------------------------------------------ Kurallar

            void Kurallar()
            {
                Label iade = null, politika = null;
                K.KuralPenceresi(Dil.L("Sipariş kuralları"), ust =>
                {
                    if (UpgradeManager.I.SmartDispatch)
                        K.KuralAnahtari(ust, "para", Dil.L("Kârı öncele"), Dil.L("kapalıysa en hızlı kurye"), Dil.L("Atamada kârı öncele (kapalıysa en hızlı kurye)"),
                                        () => OrderManager.I.prioritizeProfit, v => OrderManager.I.prioritizeProfit = v);
                    else
                        K.KuralYeri(ust, "rota", Dil.L("Basit atama: en yakın kuryeye teklif eder. Akıllı atama Şirket > Geliştirme'de.")).kok.AddToClassList("ks-genis");
                    K.Cizgi(ust);
                    K.KuralSatiri(ust, "fis", Dil.L("İade politikası"), null, Dil.L("İade politikası (müşteri \"gelmedi / eksik geldi\" deyip iade isterse):"),
                                             Dolandiricilik.PolitikaAdlari, () => Dolandiricilik.Politika, v => { Dolandiricilik.Politika = v; K.KuralTik(); });
                    politika = K.Yazi(ust, "", "k-soluk", "k-sar", "ks-aciklama");
                    K.KuralAnahtari(ust, "kilit", Dil.L("Kara liste"), Dil.L("şaka sipariş veren adresler"), Dil.L("Kara liste: şaka sipariş veren adreslerden sipariş alma"),
                                    () => Dolandiricilik.KaraListe, v => Dolandiricilik.KaraListe = v);
                    K.Cizgi(ust);
                    iade = K.Yazi(ust, "", "k-soluk", "k-sar");
                }, () =>
                {
                    if (politika != null) U.Metin(politika, Dolandiricilik.PolitikaAciklama(Dolandiricilik.Politika));
                    if (iade != null) U.Metin(iade, Dolandiricilik.BugunOzet());
                });
            }

            // ------------------------------------------------------------------ yenileme

            readonly List<K.UyariOge> uyariListe = new List<K.UyariOge>();

            public override void Yenile()
            {
                var om = OrderManager.I;
                if (om == null || GameClock.I == null || CourierManager.I == null || EconomyManager.I == null) return;
                int robotYolda = RobotFilo.I != null ? RobotFilo.I.Yolda : 0;
                sekmeler.Sayi(0, om.Pending.Count, true);
                sekmeler.Sayi(1, om.Active.Count + robotYolda, false);
                sekmeler.Sayi(2, EconomyManager.I.Today.deliveries, false);
                sekmeler.Yenile();
                for (int i = 0; i < 3; i++) U.Goster(sayfalar[i], i == sayfa);
                if (sayfa == 0) BekleyenYenile(om);
                else if (sayfa == 1) YoldaYenile(robotYolda);
                else BitenYenile(om);
            }

            void BekleyenYenile(OrderManager om)
            {
                uyariListe.Clear();
                if (om.IsBusy)
                    uyariListe.Add(new K.UyariOge
                    {
                        metin = Dil.F("{0} sipariş bekliyor, {1} kurye boşta", om.AktifBekleyen, om.IdleCourierCount()),
                        ipucu = Dil.L("YOĞUNLUK: bekleyen sipariş boştaki kuryeden fazla. Bazı müşteriler sipariş vermiyor (bir kısmı düşük puan bırakıyor), teslimat alanı daraldı. Çözüm: daha çok kurye ya da boost; kurye hesapların doluysa yeni dükkan alma."),
                        dugme = Dil.L("Prim aç"),
                        tik = TabOpen(Tab.Kampanyalar) ? () => ui.SekmeyeGit(Tab.Kampanyalar) : (System.Action)null,
                    });
                uyari.Ayarla(uyariListe);

                var ks = KurumsalSiparisler.I;
                bool teklif = ks != null && ks.Teklifler.Count > 0;
                U.Goster(kurumsalKap, teklif);
                kurumsal.Esitle(teklif ? ks.Teklifler : teklifYok);
                if (teklif)
                {
                    float h = Mathf.Min(2, ks.Teklifler.Count) * 73f;
                    if (kurumsalKap.style.height != h) kurumsalKap.style.height = h;
                }

                if (secili == null || !om.Pending.Contains(secili)) { secili = om.Pending.Count > 0 ? om.Pending[0] : null; hepsi = false; }
                U.Goster(bosKutu, om.Pending.Count == 0);
                if (om.Pending.Count == 0) BosAdim(); else bosAni = -10f;
                U.Goster(liste.kaydir, om.Pending.Count > 0);
                liste.Esitle(om.Pending);

                U.Goster(otoKilit, om.otoAtamaKilitli);
                U.Goster(otoAcik, !om.otoAtamaKilitli);
                if (om.otoAtamaKilitli)
                {
                    // İki koşuldan yakın olanı: teslimat ya da kurye
                    int t = Mathf.Min(EconomyManager.I.Year.deliveries, OrderManager.OtoAtamaTeslim), k = Mathf.Min(OrderManager.KuryeSayisiKurucuHaric, OrderManager.OtoAtamaKurye);
                    float a = t / (float)OrderManager.OtoAtamaTeslim, b = k / (float)OrderManager.OtoAtamaKurye;
                    otoCubuk.Ayarla(Mathf.Max(a, b), K.Sari);
                    U.Metin(otoSayi, a >= b ? Dil.F("{0} / {1} teslimat", t, OrderManager.OtoAtamaTeslim) : Dil.F("{0} / {1} kurye", k, OrderManager.OtoAtamaKurye));
                }
                else otoAnahtar.Yenile();
                DetayYenile();
            }

            void YoldaYenile(int robotYolda)
            {
                yoldakiler.Clear();
                foreach (var c in CourierManager.I.Couriers) if (c.OrderCount > 0) yoldakiler.Add(c);
                yolda.Esitle(yoldakiler);
                U.Goster(yolda.kaydir, yoldakiler.Count > 0);
                U.Goster(yoldaBos, yoldakiler.Count == 0);
                bool r = RobotFilo.I != null && RobotFilo.I.Robotlar.Count > 0;
                U.Goster(robot.kok, r);
                if (r) robot.Ayarla(RobotFilo.I.DurumMetni());
            }

            void BitenYenile(OrderManager om)
            {
                teslim.Ayarla(EconomyManager.I.Today.deliveries.ToString());
                toplu.Ayarla(om.batchedToday.ToString());
                int k = om.busyLostToday + om.lostToday + om.cancelledToday + om.heavyLostToday + om.menzilLostToday;
                kayip.Ayarla(k.ToString(), k > 0 ? "k-kotu" : null);
                son.Esitle(om.History);
                U.Goster(son.kaydir, om.History.Count > 0);
                U.Goster(sonBos, om.History.Count == 0);
            }
        }
    }
}
