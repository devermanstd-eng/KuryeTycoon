using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Siparişler penceresi (UI Toolkit). Her bekleyen sipariş tek satır: kalan süre · dükkan ve kısa bilgi · gelir · tek "Ata" düğmesi.
    /// Satıra tıklayınca ayrıntı açılır (adres, ürünler, ücret dökümü, bütün uygun kuryeler).
    /// Altında yoldaki kuryeler ve son teslimatlar, yine tek satır.
    /// </summary>
    public partial class GameUI
    {
        class UiSiparisler : UiSekme
        {
            U.Onay otoAta, karOncele, karaListe;
            U.Secenekler iadePolitikasi;
            Label iadeOzet;
            Label elleNot, basitNot, yogunluk, kayipOzet, bekleyenBaslik, bekleyenBos, yoldaBaslik, robotNot, sonBaslik, kurumsalBaslik, kurumsalNot;
            VisualElement kurumsalKap;
            U.Liste<int, KurumsalSiparisler.Teklif, KurumsalSatir> kurumsal;

            class KurumsalSatir
            {
                public VisualElement kok;
                public Label ad, alt, durum;
                public Button kabul, red;
                public KurumsalSiparisler.Teklif t;
            }
            VisualElement bekleyenKap, yoldaKap, sonKap;
            U.Liste<int, Order, Satir> bekleyen;
            U.Liste<Courier, Courier, YoldaSatir> yolda;
            U.Liste<int, Order, SonSatir> son;
            readonly HashSet<int> acik = new HashSet<int>();
            const int GosterMax = 20;

            // Krem görünüm (UiOyunKrem.cs): solda liste, sağda seçili siparişin ayrıntısı; kurallar kapalı kutuda
            VisualElement kremSag, kremKural;
            Button kremKuralDugme;
            Label kremBos;

            class Satir
            {
                public VisualElement kok, satir, ayrinti, kuryeKap;
                public Label sure, ad, alt, tutar, ataYok, adres, bina, urunler, notu, ucret, nakit, reddedenler;
                public Button ata;
                public Order o;
                public Courier enIyi;
                public U.Liste<Courier, Courier, KuryeSecim> kuryeler;
                public Label detNo, detSure, detAd, detGelir;   // krem ayrıntı başlığı
            }

            class KuryeSecim
            {
                public VisualElement kok, simge, yuz;
                public Label yazi;
                public Button ata;
                public Courier c;
            }

            class YoldaSatir { public VisualElement kok, simge; public Label yazi; }
            class SonSatir { public VisualElement kok; public Label baslik, yazi, kar; }

            protected override void Kur()
            {
                var om = OrderManager.I;
                var tam = kok;
                VisualElement kok_ = null;
                if (U.Krem)
                {
                    // Aşağıdaki kurulum "kok"a ekler: krem görünümde sol sütun (kurallar kutusu ayrı)
                    tam.AddToClassList("krem-iki");
                    kok_ = U.El(tam, "krem-sol");
                    kremSag = U.El(tam, "krem-sag");
                    kremBos = U.Yazi(kremSag, Dil.L("Bekleyen sipariş yok."), "kucuk", "soluk");
                    // Sağ sütun liste kayarken yerinde kalır
                    ui.pencereKaydir.verticalScroller.valueChanged += v =>
                    {
                        if (kremSag.panel != null) kremSag.style.translate = new Translate(0f, v);
                    };
                    kok = kok_;
                }
                otoAta = U.OnayEkle(kok, Dil.L("Otomatik atama (dispatcher)"), () => OrderManager.I.autoAssign,
                                    v => { if (!OrderManager.I.otoAtamaKilitli) OrderManager.I.autoAssign = v; });
                elleNot = U.Yazi(kok, "", "kucuk", "uyari-renk");   // u128: otomatik atama kilitliyken
                if (U.Krem)
                {
                    var satirUst = U.Gecirgen(kok, "satir");
                    satirUst.Insert(0, otoAta.kok);
                    U.Gecirgen(satirUst, "bosluk");
                    kremKuralDugme = U.Dugme(satirUst, Dil.L("Kurallar") + " ▼", () =>
                    {
                        bool ac = !U.Gorunur(kremKural);
                        U.Goster(kremKural, ac);
                        U.Metin(kremKuralDugme, Dil.L("Kurallar") + (ac ? " ▲" : " ▼"));
                    }, "kucuk-dg");
                    kremKural = U.El(kok, "krem-kural");
                    U.Goster(kremKural, false);
                    kok = kremKural;   // atama ve iade kuralları kutuya
                }
                karOncele = U.OnayEkle(kok, Dil.L("Atamada kârı öncele (kapalıysa en hızlı kurye)"), () => OrderManager.I.prioritizeProfit,
                                       v => OrderManager.I.prioritizeProfit = v);
                basitNot = U.Yazi(kok, Dil.L("Basit atama: en yakın kuryeye teklif eder. Akıllı atama Şirket > Geliştirme'de."), "kucuk", "soluk");
                yogunluk = U.Yazi(kok, Dil.L("YOĞUNLUK: bekleyen sipariş boştaki kuryeden fazla. Bazı müşteriler sipariş vermiyor (bir kısmı düşük puan bırakıyor), teslimat alanı daraldı. Çözüm: daha çok kurye ya da boost; kurye hesapların doluysa yeni dükkan alma."),
                                  "kucuk", "uyari-renk");
                yogunluk.style.marginTop = 4;
                kayipOzet = U.Yazi(kok, "", "kucuk", "soluk");

                // Dolandırıcılık ve iade (Dolandiricilik.cs)
                var iadeBaslik = U.Yazi(kok, Dil.L("İade politikası (müşteri \"gelmedi / eksik geldi\" deyip iade isterse):"), "kucuk", "soluk");
                iadeBaslik.style.marginTop = 8;
                iadePolitikasi = U.SecenekEkle(kok, Dolandiricilik.PolitikaAdlari, () => Dolandiricilik.Politika, v => Dolandiricilik.Politika = v);
                ui.Ipucu(iadePolitikasi.kok, () => Dolandiricilik.PolitikaAciklama(Dolandiricilik.Politika));
                karaListe = U.OnayEkle(kok, Dil.L("Kara liste: şaka sipariş veren adreslerden sipariş alma"), () => Dolandiricilik.KaraListe, v => Dolandiricilik.KaraListe = v);
                iadeOzet = U.Yazi(kok, "", "kucuk", "soluk");
                if (U.Krem) { kok = kok_; kok.Add(yogunluk); }
                kayipOzet.style.marginTop = 4;
                ui.Ipucu(kayipOzet, () =>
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
                });

                // Kurumsal (catering) teklifler: kabul edilirse teslim saatinden ~50 dk önce sipariş açılır
                kurumsalBaslik = U.Bolum(kok, Dil.L("KURUMSAL SİPARİŞLER"));
                kurumsalNot = U.Yazi(kok, "", "minik", "soluk");
                kurumsalNot.style.marginBottom = 4;
                kurumsalKap = U.El(kok, "kolon");
                kurumsal = new U.Liste<int, KurumsalSiparisler.Teklif, KurumsalSatir>(kurumsalKap, t => t.no, t =>
                {
                    var r = new KurumsalSatir { t = t };
                    r.kok = U.El(null, "satir-kart");
                    var ana = U.Gecirgen(r.kok, "siparis-ana");
                    ana.style.marginLeft = 0;
                    r.ad = U.Kalin(ana, "", "siparis-ad");
                    r.alt = U.Yazi(ana, "", "siparis-alt");
                    r.durum = U.Kalin(r.kok, "", "cip");
                    r.kabul = U.Dugme(r.kok, Dil.L("Kabul et"), () => { KurumsalSiparisler.I.KabulEt(r.t); ui.UiSekmeyiYenile(); }, "kucuk-dg");
                    r.red = U.Dugme(r.kok, Dil.L("Reddet"), () => { KurumsalSiparisler.I.Reddet(r.t); ui.UiSekmeyiYenile(); }, "kucuk-dg");
                    return r;
                }, r => r.kok, (r, t) =>
                {
                    r.t = t;
                    U.Metin(r.ad, Dil.F("{0} · {1} kişi · {2}", t.ofisAdi, t.kisi, t.dukkan.Name));
                    U.Metin(r.alt, Dil.F("Teslim {0} · ücret {1} + zamanında prim {2} · {3}", KurumsalSiparisler.SaatYazi(t.teslimAt), Ft(t.ucret), Ft(t.odul), GameData.KgText(t.kg)));
                    bool karar = !t.kabul && !t.bitti;
                    U.Goster(r.kabul, karar);
                    U.Goster(r.red, karar);
                    string durum = t.bitti ? (t.basarili ? Dil.L("Teslim ✓") : t.kabul ? (t.siparis != null && t.siparis.status == OrderStatus.Teslim ? Dil.L("Geç teslim") : Dil.L("Kaçtı")) : Dil.L("Kapandı"))
                                 : !t.kabul ? Dil.F("{0}'e kadar", KurumsalSiparisler.SaatYazi(t.sonKabul))
                                 : !t.siparisVerildi ? Dil.L("Kabul edildi") : t.siparis != null && t.siparis.courier != null ? Dil.L("Yolda") : Dil.L("Kurye bekliyor");
                    U.Metin(r.durum, durum);
                    U.CipRengi(r.durum, t.bitti ? (t.basarili ? U.Iyi : U.Kotu) : t.kabul ? UITheme.Accent : U.Uyari);
                });

                bekleyenBaslik = U.Bolum(kok, Dil.L("BEKLEYEN"));
                bekleyenBos = U.Yazi(kok, Dil.L("Bekleyen sipariş yok."), "kucuk", "soluk");
                bekleyenKap = U.El(kok, "kolon");
                bekleyen = new U.Liste<int, Order, Satir>(bekleyenKap, o => o.id, SatirKur, s => s.kok, SatirYenile);

                yoldaBaslik = U.Bolum(kok, Dil.L("YOLDA"));
                robotNot = U.Yazi(kok, "", "kucuk", "soluk");
                yoldaKap = U.El(kok, "kolon");
                yolda = new U.Liste<Courier, Courier, YoldaSatir>(yoldaKap, c => c, c =>
                {
                    var y = new YoldaSatir();
                    y.kok = U.Gecirgen(null, "satir");
                    y.kok.style.minHeight = 22;
                    y.simge = U.Simge(y.kok, Icons.Of(c.vehicle), U.Soluk, 14f, "mini-simge");
                    y.yazi = U.Yazi(y.kok, "", "kucuk", "tek-satir", "esnek");
                    return y;
                }, y => y.kok, (y, c) =>
                {
                    U.SimgeAyarla(y.simge, Icons.Of(c.vehicle), U.Soluk);
                    string ids = c.CurrentOrder != null ? "#" + c.CurrentOrder.id : "";
                    foreach (var q in c.QueuedOrders) ids += " #" + q.id;
                    U.Metin(y.yazi, Dil.F("{0} · {1}/{2} paket · {3} · {4}", c.ShortName, c.OrderCount, c.EffectiveCapacity, ShortState(c), ids));
                });

                sonBaslik = U.Bolum(kok, Dil.L("SON TESLİMATLAR"));
                sonKap = U.El(kok, "kolon");
                // u174: son teslimatlar küçük kartlar: solda sipariş ve dükkan, altında kurye / mesafe / puan / etiket; sağda kâr
                son = new U.Liste<int, Order, SonSatir>(sonKap, o => o.id, o =>
                {
                    var s = new SonSatir();
                    s.kok = U.Gecirgen(null, "son-kart");
                    var sol = U.Gecirgen(s.kok, "kolon", "esnek");
                    s.baslik = U.Kalin(sol, "", "son-baslik", "tek-satir");
                    s.yazi = U.Yazi(sol, "", "son-alt", "tek-satir");
                    s.kar = U.Kalin(s.kok, "", "son-kar");
                    return s;
                }, s => s.kok, (s, o) =>
                {
                    string kim = o.courier != null ? o.courier.ShortName : o.robot ? Dil.L("robot") : "—";
                    string ek = o.keptByCourier ? Dil.L(" · müşteriye ulaşılamadı") : o.deliveredCold ? " · " + SicakYemek.Etiket(o) : o.dolap ? Dil.L(" · dolaba") : o.batched ? Dil.L(" · toplu") : "";
                    string yildiz = o.keptByCourier ? Dil.L("puan yok") : $"★{o.rating:0.0}";
                    U.Metin(s.baslik, (o.ozelTur >= 0 ? $"★ {OzelSiparisler.Adlar[o.ozelTur]} · " : "") + $"#{o.id} {o.shop.Name}");
                    U.Metin(s.yazi, $"→ {kim} · {GameData.KmText(o.distance)} · {yildiz}{ek}");
                    U.Metin(s.kar, (o.Profit >= 0 ? "+" : "") + Ft(o.Profit));
                    U.Renk(s.kar, o.Profit >= 0 ? U.Iyi : U.Kotu);
                    U.Renk(s.baslik, o.keptByCourier ? U.Uyari : o.ozelTur >= 0 ? OzelSiparisler.Renk : U.YaziRengi);
                    U.Renk(s.yazi, o.keptByCourier || o.deliveredCold ? U.Uyari : U.Soluk);
                });
                kok = tam;
            }

            Satir SatirKur(Order o)
            {
                var s = new Satir { o = o };
                s.kok = U.El(null, "kolon");
                s.satir = U.Tikla(U.El(s.kok, "satir-kart"), () =>
                {
                    if (kremSag != null) { acik.Clear(); acik.Add(s.o.id); Yenile(); return; }   // krem: tek seçim, sağda
                    if (!acik.Remove(s.o.id)) acik.Add(s.o.id);
                    SatirYenile(s, s.o);
                });
                s.sure = U.Kalin(s.satir, "", "sure");
                if (kremSag != null) s.sure.AddToClassList("krem-sure");
                var ana = U.Gecirgen(s.satir, "siparis-ana");
                s.ad = U.Kalin(ana, "", "siparis-ad");
                s.alt = U.Yazi(ana, "", "siparis-alt");
                s.tutar = U.Kalin(s.satir, "", "tutar");
                s.ata = U.Dugme(s.satir, Dil.L("Ata"), () =>
                {
                    if (s.enIyi != null) { OrderManager.I.Assign(s.o, s.enIyi, true); ui.UiSekmeyiYenile(); }
                }, "kucuk-dg");
                s.ataYok = U.Yazi(s.satir, "", "minik", "soluk");
                s.ataYok.style.marginLeft = 8;
                s.ataYok.style.maxWidth = 120;

                s.ayrinti = U.El(kremSag ?? s.kok, "ayrinti");
                if (kremSag != null)
                {
                    s.ayrinti.userData = o.id;
                    var du = U.Gecirgen(s.ayrinti, "krem-det-ust");
                    s.detNo = U.Yazi(du, "", "kucuk", "soluk");
                    s.detSure = U.Kalin(du, "", "kucuk");
                    s.detAd = U.Kalin(s.ayrinti, "", "krem-det-ad");
                }
                s.adres = U.Yazi(s.ayrinti, "", "kucuk");
                s.bina = U.Yazi(s.ayrinti, "", "kucuk", "soluk");
                s.urunler = U.Yazi(s.ayrinti, "", "kucuk", "soluk");
                s.notu = U.Yazi(s.ayrinti, "", "kucuk");
                s.notu.style.unityFontStyleAndWeight = FontStyle.Italic;
                s.nakit = U.Yazi(s.ayrinti, "", "kucuk", "uyari-renk");
                s.reddedenler = U.Yazi(s.ayrinti, "", "kucuk", "uyari-renk");
                s.ucret = U.Yazi(s.ayrinti, "", "minik", "soluk");
                s.ucret.style.marginTop = 4;
                if (kremSag != null)
                {
                    U.Gecirgen(s.ayrinti, "krem-kesik");
                    var dg = U.Gecirgen(s.ayrinti, "satir", "krem-det-ust");
                    U.Kalin(dg, Dil.L("Şirketin geliri"));
                    s.detGelir = U.Kalin(dg, "", "krem-det-gelir");
                }
                U.Bolum(s.ayrinti, Dil.L("UYGUN KURYELER"));
                s.kuryeKap = U.El(s.ayrinti, "kolon");
                s.kuryeler = new U.Liste<Courier, Courier, KuryeSecim>(s.kuryeKap, c => c, c => KuryeSecimKur(s, c), k => k.kok,
                    (k, c) => KuryeSecimYenile(s, k));
                return s;
            }

            KuryeSecim KuryeSecimKur(Satir s, Courier c)
            {
                var k = new KuryeSecim { c = c };
                k.kok = U.Gecirgen(null, "satir");
                k.kok.style.minHeight = 28;
                if (kremSag != null) { k.kok.AddToClassList("krem-kurye"); k.yuz = U.Gecirgen(k.kok, "krem-yuz"); }
                k.simge = U.Simge(k.kok, Icons.Of(c.vehicle), U.YaziRengi, kremSag != null ? 0f : 14f, "mini-simge");
                k.yazi = U.Yazi(k.kok, "", "kucuk", "tek-satir", "esnek");
                k.ata = U.Dugme(k.kok, Dil.L("Ata"), () => { OrderManager.I.Assign(s.o, k.c, true); ui.UiSekmeyiYenile(); }, "kucuk-dg");
                return k;
            }

            void KuryeSecimYenile(Satir s, KuryeSecim k)
            {
                var eco = EconomyManager.I;
                var o = s.o;
                var c = k.c;
                int need = eco.RequiredAssignProfit(o);
                bool rejected = o.rejectedBy.Contains(c);
                int p = eco.ProfitIf(o, c);
                int pay = eco.CourierPay(c, o.distance);
                int courierGets = pay + CampaignManager.I.BoostAmount(pay);
                string mood = c.LikesOffer(o, courierGets) ? "" : Dil.L(" · beğenmeyebilir");
                string txt = rejected ? Dil.F("{0} · reddetti", c.ShortName)
                           : p >= need ? Dil.F("{0} · kurye {1} · kâr +{2}{3}", c.ShortName, Ft(courierGets), Ft(p), mood)
                           : p >= 0 ? Dil.F("{0} · kâr az ({1})", c.ShortName, Ft(p))
                           : Dil.F("{0} · zarar {1}", c.ShortName, Ft(p));
                U.Metin(k.yazi, txt);
                if (k.yuz != null)
                {
                    var tex = Portraits.Doku(c.courierName, Portraits.MoodOf(c.morale), CompanyProfile.Primary);
                    if (tex != null && k.yuz.style.backgroundImage.value.texture != tex) k.yuz.style.backgroundImage = new StyleBackground(tex);
                    U.Sinif(k.kok, "ilk-kurye", c == s.enIyi);
                    U.Sinif(k.ata, "ana-dg", c == s.enIyi);
                }
                U.Renk(k.yazi, p >= need && !rejected ? U.YaziRengi : U.Soluk);
                k.ata.SetEnabled(p >= need && !rejected);
            }

            static bool Uygun(Order o, Courier c) =>
                c.CanTakeMore && c.CanCarry(o) && (!o.cashPay || c.CanTakeCash(o.CashAmount));

            void SatirYenile(Satir s, Order o)
            {
                s.o = o;
                var om = OrderManager.I;
                var eco = EconomyManager.I;
                float now = GameClock.I.TotalMinutes;
                float kalan = Mathf.Max(0f, o.createdAt + om.pendingTimeout - now);
                if (o.planli || o.kargo) kalan = Mathf.Max(0f, o.deadlineAt - now);   // planlı/kargo: teslim saatine kalan
                bool bekletiliyor = o.holdUntil > now;
                U.Metin(s.sure, bekletiliyor ? Dil.F("{0:0} dk sonra", (o.holdUntil - now)) : $"{kalan:0} dk");
                U.CipRengi(s.sure, bekletiliyor ? U.Notr : kalan <= 5f ? U.Kotu : kalan <= 10f ? U.Uyari : U.Notr);
                if (kremSag != null)
                {
                    U.Metin(s.sure, Dil.F("{0:0} dk", bekletiliyor ? o.holdUntil - now : kalan).Replace(" ", "\n"));
                    bool az = !bekletiliyor && kalan <= 5f;
                    U.Zemin(s.sure, bekletiliyor ? new Color32(227, 215, 187, 255) : az ? new Color32(242, 73, 63, 255) : kalan <= 10f ? new Color32(255, 195, 31, 255) : new Color32(143, 207, 157, 255));
                    U.Renk(s.sure, az ? Color.white : U.YaziRengi);
                }
                U.Metin(s.ad, (o.ozelTur >= 0 ? $"★ {OzelSiparisler.Adlar[o.ozelTur]} · " : "") + $"#{o.id} {o.shop.Name}" + (o.ekspres ? Dil.L(" · EKSPRES") : o.planli ? Dil.L(" · planlı") : o.kargo ? Dil.L(" · kargo") : ""));
                var bilgi = new List<string> { GameData.KmText(o.distance), GameData.KgText(o.weightKg), o.CustomerTypeName };
                if (o.ekspres) bilgi.Add(Dil.F("{0:0} dk sözü: {1:0} dk kaldı", HizmetSeviyeleri.EkspresSoz, Mathf.Max(0f, o.deadlineAt - now)));
                if (bekletiliyor) bilgi.Add(Dil.L("saati gelince atanır"));
                if (o.IsHeavy) bilgi.Add(Dil.L("ağır: araba"));
                else if (!GameData.Vehicles[0].Ulasir(o.distance)) bilgi.Add(Dil.F("uzak: {0}", GameData.MenzilIcinArac(o.distance)));
                if (o.cashPay) bilgi.Add("nakit");
                if (o.dolap) bilgi.Add("dolaba");
                if (o.UsesStairs && o.floor >= 4) bilgi.Add(Dil.F("{0}. kat merdiven", o.floor));
                if (o.priceDeclines > 0) bilgi.Add(Dil.F("{0} red", o.priceDeclines));
                U.Metin(s.alt, string.Join(" · ", bilgi));
                U.Metin(s.tutar, Ft(o.CompanyIncome));

                // En kârlı uygun kurye tek düğmede
                Courier best = null;
                int bestP = int.MinValue, eligible = 0;
                int need = eco.RequiredAssignProfit(o);
                foreach (var c in CourierManager.I.Couriers)
                {
                    if (!Uygun(o, c)) continue;
                    eligible++;
                    if (o.rejectedBy.Contains(c)) continue;
                    int p = eco.ProfitIf(o, c);
                    if (p >= need && p > bestP) { bestP = p; best = c; }
                }
                s.enIyi = best;
                U.Goster(s.ata, best != null);
                U.Goster(s.ataYok, best == null);
                if (best != null) U.Metin(s.ata, Dil.F("Ata: {0}", best.ShortName));
                else U.Metin(s.ataYok, eligible == 0 ? (o.IsHeavy ? Dil.L("Arabalı kurye yok") : Dil.L("Müsait kurye yok")) : Dil.L("Kâr eden yok"));

                bool ac = acik.Contains(o.id);
                U.Sinif(s.satir, "acik", ac);
                U.Goster(s.ayrinti, ac);
                if (!ac) return;
                if (kremSag != null)
                {
                    U.Metin(s.detNo, Dil.F("Sipariş #{0}", o.id));
                    U.Metin(s.detSure, bekletiliyor ? Dil.L("saati gelince atanır") : Dil.F("{0:0} dk kaldı", kalan));
                    U.Renk(s.detSure, kalan <= 5f ? U.Kotu : U.Soluk);
                    U.Metin(s.detAd, o.shop.Name);
                    U.Metin(s.detGelir, Ft(o.CompanyIncome));
                }
                U.Metin(s.adres, $"{o.customerName} — {o.AddressText}");
                U.Metin(s.bina, o.BuildingText);
                U.Metin(s.urunler, Dil.F("Sipariş ({0} ürün): {1}", o.ItemCount, o.ItemsText));
                U.Goster(s.notu, !string.IsNullOrEmpty(o.customerNote));
                U.Metin(s.notu, Dil.F("Not: \"{0}\"", o.customerNote));
                U.Goster(s.nakit, o.cashPay);
                if (o.cashPay) U.Metin(s.nakit, Dil.F("Nakit: müşteri {0} verecek, tutar {1}, para üstü {2}.", Ft(o.cashGiven), Ft(o.CashAmount), Ft(o.CashChange)));
                bool red = o.priceDeclines > 0 || o.shopQueue;
                U.Goster(s.reddedenler, red);
                if (red) U.Metin(s.reddedenler, o.shopQueue ? Dil.L("Önceki kurye dükkandaki sıra yüzünden bıraktı.")
                                                           : Dil.L("Kuryeler kazancı beğenmedi: bonus çarpanı ya da boost kabul edilmesini kolaylaştırır."));
                U.Metin(s.ucret, Dil.F("Sepet {0} · komisyon {1} + teslimat ücreti {2} = gelir {3}\n", Ft(o.basket), Ft(o.commissionIncome), Ft(o.deliveryFee), Ft(o.CompanyIncome)) +
                                 Dil.F("Teslimat ücreti: taban {0} + {1} × {2} = {3}", Ft(o.feeBase), GameData.KmText(o.distance), Ft(eco.feePerKm), Ft(o.feeKm)) +
                                 (o.feeWeather > 0 ? Dil.F(" + kötü hava {0}", Ft(o.feeWeather)) : "") +
                                 (o.feeExtra > 0 ? Dil.F(" + ek {0} (kurye ücretini karşılamak için)", Ft(o.feeExtra)) : ""));
                var uygunlar = new List<Courier>();
                foreach (var c in CourierManager.I.Couriers) if (Uygun(o, c)) uygunlar.Add(c);
                uygunlar.Sort((a, b) => eco.ProfitIf(o, b).CompareTo(eco.ProfitIf(o, a)));
                s.kuryeler.Esitle(uygunlar);
            }

            public override void Yenile()
            {
                var om = OrderManager.I;
                if (om == null) return;
                otoAta.Yenile();
                otoAta.kok.SetEnabled(!om.otoAtamaKilitli);
                U.Goster(elleNot, om.otoAtamaKilitli);
                if (om.otoAtamaKilitli)
                    U.Metin(elleNot, Dil.L("Elle atama: her siparişi bir kuryeye sen ver (satırdaki \"Ata\" en uygun kuryeye, açınca kurye seçip \"Ata\"). ") +
                                     Dil.F("Otomatik atama açılır: {0}.", om.OtoAtamaIlerleme));
                iadePolitikasi.Yenile();
                karaListe.Yenile();
                U.Metin(iadeOzet, Dolandiricilik.BugunOzet());
                bool akilli = UpgradeManager.I.SmartDispatch;
                U.Goster(karOncele.kok, akilli);
                if (akilli) karOncele.Yenile();
                U.Goster(basitNot, !akilli);
                U.Goster(yogunluk, om.IsBusy);
                int lostTotal = om.busyLostToday + om.lostToday + om.cancelledToday + om.heavyLostToday + om.menzilLostToday;
                U.Metin(kayipOzet, Dil.F("Bugün kaybedilen sipariş: {0} · toplu teslimat: {1}  (ayrıntı için üstüne gel)", lostTotal, om.batchedToday));

                var ks = KurumsalSiparisler.I;
                bool kurumsalVar = ks != null && ks.Teklifler.Count > 0;
                U.Goster(kurumsalBaslik.parent, kurumsalVar);
                U.Goster(kurumsalNot, kurumsalVar);
                if (kurumsalVar)
                {
                    int egitimli = KuryeEgitim.Sayi(KuryeEgitim.Tur.Catering);
                    U.Metin(kurumsalNot, egitimli > 0 ? Dil.F("Catering eğitimli kurye: {0} (motor/araba). Zamanında teslim: prim, itibar, dükkan memnuniyeti.", egitimli)
                                                      : Dil.L("Catering eğitimli kuryen yok: Ekip > Kuryeler > kart > Eğitim (motorlu ya da arabalı kurye)."));
                    kurumsal.Esitle(ks.Teklifler);
                }
                else kurumsal.Esitle(new List<KurumsalSiparisler.Teklif>());

                U.Metin(bekleyenBaslik, Dil.F("BEKLEYEN ({0})", om.Pending.Count));
                U.Goster(bekleyenBos, om.Pending.Count == 0);
                var gosterilen = om.Pending.Count > GosterMax ? om.Pending.GetRange(0, GosterMax) : om.Pending;
                if (kremSag != null)
                {
                    acik.RemoveWhere(id => !om.Pending.Exists(p => p.id == id));
                    if (acik.Count == 0 && gosterilen.Count > 0) acik.Add(gosterilen[0].id);   // hep biri seçili
                    for (int i = kremSag.childCount - 1; i >= 0; i--)   // gitmiş siparişin ayrıntısı
                        if (kremSag[i].userData is int id && !gosterilen.Exists(p => p.id == id)) kremSag.RemoveAt(i);
                    U.Goster(kremBos, gosterilen.Count == 0);
                }
                bekleyen.Esitle(gosterilen);
                acik.RemoveWhere(id => !om.Pending.Exists(p => p.id == id));

                int robotYolda = RobotFilo.I != null ? RobotFilo.I.Yolda : 0;
                U.Metin(yoldaBaslik, robotYolda > 0 ? Dil.F("YOLDA ({0} + {1} ROBOTTA)", om.Active.Count, robotYolda) : Dil.F("YOLDA ({0})", om.Active.Count));
                bool robot = RobotFilo.I != null && RobotFilo.I.Robotlar.Count > 0;
                U.Goster(robotNot, robot);
                if (robot) U.Metin(robotNot, RobotFilo.I.DurumMetni());
                var yoldakiler = new List<Courier>();
                foreach (var c in CourierManager.I.Couriers) if (c.OrderCount > 0) yoldakiler.Add(c);
                yolda.Esitle(yoldakiler);

                var sonlar = om.History.Count > 8 ? om.History.GetRange(0, 8) : om.History;
                U.Goster(sonBaslik.parent, sonlar.Count > 0);
                son.Esitle(sonlar);
            }
        }

        /// <summary>Bir işlemden sonra açık sekmeyi hemen yeniler (tıklama sonucu beklemeden görünsün).</summary>
        void UiSekmeyiYenile()
        {
            if (gosterilenSekme.HasValue && uiSekmeler.TryGetValue(gosterilenSekme.Value, out var s)) s.Yenile();
        }
    }
}
