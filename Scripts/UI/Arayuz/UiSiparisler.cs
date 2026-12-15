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
            U.Onay otoAta;
            U.AyarSatiri karOncele, karaListe, basitAtama, iadeSatir;   // u277: ayar satırları
            U.Secenekler iadePolitikasi;
            VisualElement iadeHaplar;
            Label hapIade, hapSaka, hapEngel, hapIadeKayip;
            Label elleNot, bekleyenBaslik, bekleyenBos, yoldaBaslik, yoldaBos, robotNot, sonBaslik, kurumsalBaslik, kurumsalNot;
            VisualElement kurumsalKap, yogunlukSerit;
            // u275: üstte özet şeridi, altta katlanır ayarlar
            U.OzetHap hapBekleyen, hapYolda, hapTeslim, hapKayip;
            U.Katlanir ayarlar;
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

            class Satir
            {
                public VisualElement kok, satir, ayrinti, kuryeKap;
                public Label sure, ad, alt, tutar, ataYok, musteri, adres, bina, urunler, notu, nakit, reddedenler, sepet, komisyon, teslimUcret;
                public VisualElement haplar, paraHaplar;
                public Button ata;
                public Order o;
                public Courier enIyi;
                public U.Liste<Courier, Courier, KuryeSecim> kuryeler;
            }

            class KuryeSecim
            {
                public VisualElement kok;
                public Label yazi, arac, uyari, kar;
                public Button ata;
                public Courier c;
            }

            class YoldaSatir { public VisualElement kok, simge; public Label yazi; }
            class SonSatir { public VisualElement kok; public Label baslik, yazi, kar; }

            protected override void Kur()
            {
                // u275: önce bir bakışta özet (bekleyen, yolda, bugün teslim, kayıp), sonra atama satırı ve listeler; uzun açıklamalar
                // ipucunda; seyrek değişen ayarlar (kâr önceliği, iade politikası, kara liste) en altta katlanır bölümde.
                var ozet = U.OzetSeridi(kok);
                hapBekleyen = U.OzetHapEkle(ozet, Dil.L("BEKLEYEN"));
                hapYolda = U.OzetHapEkle(ozet, Dil.L("YOLDA"));
                hapTeslim = U.OzetHapEkle(ozet, Dil.L("BUGÜN TESLİM"));
                hapKayip = U.OzetHapEkle(ozet, Dil.L("KAYIP"));
                hapKayip.kok.AddToClassList("son");
                ui.Ipucu(hapKayip.kok, () =>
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

                U.UyariSeridi(kok, Dil.L("Yoğunluk: bekleyen sipariş boştaki kuryeden fazla. Çözüm: daha çok kurye ya da boost."), out yogunlukSerit);
                ui.Ipucu(yogunlukSerit, () => Dil.L("YOĞUNLUK: bekleyen sipariş boştaki kuryeden fazla. Bazı müşteriler sipariş vermiyor (bir kısmı düşük puan bırakıyor), teslimat alanı daraldı. Çözüm: daha çok kurye ya da boost; kurye hesapların doluysa yeni dükkan alma."));

                var atama = U.El(kok, "atama-satir");
                otoAta = U.OnayEkle(atama, Dil.L("Otomatik atama (dispatcher)"), () => OrderManager.I.autoAssign,
                                    v => { if (!OrderManager.I.otoAtamaKilitli) OrderManager.I.autoAssign = v; });
                elleNot = U.Yazi(atama, "", "durum-hap");   // u128: otomatik atama kilitliyken ne zaman açılacağı
                ui.Ipucu(elleNot, () => Dil.L("Elle atama: her siparişi bir kuryeye sen ver (satırdaki \"Ata\" en uygun kuryeye, açınca kurye seçip \"Ata\"). ") +
                                        Dil.F("Otomatik atama açılır: {0}.", OrderManager.I.OtoAtamaIlerleme));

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
                bekleyenBos = U.Yazi(kok, Dil.L("Bekleyen sipariş yok."), "bos-durum");
                bekleyenKap = U.El(kok, "kolon");
                bekleyen = new U.Liste<int, Order, Satir>(bekleyenKap, o => o.id, SatirKur, s => s.kok, SatirYenile);

                yoldaBaslik = U.Bolum(kok, Dil.L("YOLDA"));
                robotNot = U.Yazi(kok, "", "kucuk", "soluk");
                yoldaBos = U.Yazi(kok, Dil.L("Yolda kurye yok."), "bos-durum");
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

                // u275: seyrek değişen ayarlar en altta, kapalı. u277: her ayar tek satır başlık + en çok bir kısa satır;
                // uzun açıklamalar ipucunda (kullanıcı: "böyle yazılar görsem okumaya üşenirdim").
                ayarlar = U.KatlanirEkle(kok, "siparis-ayarlar", Dil.L("Atama ve iade ayarları"));
                var g = ayarlar.govde;
                karOncele = U.AyarSatiriEkle(g, Dil.L("Kâra göre ata"), Dil.L("Kapalıysa en hızlı kurye gider"),
                                             () => OrderManager.I.prioritizeProfit, v => OrderManager.I.prioritizeProfit = v);
                basitAtama = U.AyarSatiriEkle(g, Dil.L("Basit atama"), Dil.L("En yakın kuryeye gider · akıllısı Gelişim'de"));
                ui.Ipucu(basitAtama.kok, Dil.L("Basit atama: en yakın kuryeye teklif eder. Akıllı atama Gelişim menüsünde."));
                iadeSatir = U.AyarSatiriEkle(g, Dil.L("İade isteği"), "");
                iadeSatir.kok.style.borderBottomWidth = 0;
                ui.Ipucu(iadeSatir.kok, () => Dil.L("İade politikası (müşteri \"gelmedi / eksik geldi\" deyip iade isterse):") + "\n" +
                                              Dolandiricilik.PolitikaAciklama(Dolandiricilik.Politika));
                iadePolitikasi = U.SecenekEkle(g, Dolandiricilik.PolitikaAdlari, () => Dolandiricilik.Politika, v => Dolandiricilik.Politika = v);
                iadePolitikasi.kok.AddToClassList("ayar-secenek");
                ui.Ipucu(iadePolitikasi.kok, () => Dolandiricilik.PolitikaAciklama(Dolandiricilik.Politika));
                karaListe = U.AyarSatiriEkle(g, Dil.L("Kara liste"), Dil.L("Şaka sipariş veren adresler engellenir"),
                                             () => Dolandiricilik.KaraListe, v => Dolandiricilik.KaraListe = v);
                karaListe.kok.AddToClassList("son");
                // bugünkü iade / şaka özeti: cümle yerine küçük sayı hapları (hiçbir şey yoksa gizli)
                iadeHaplar = U.HapSatiri(g);
                hapIade = U.Yazi(iadeHaplar, "", "hap");
                hapSaka = U.Yazi(iadeHaplar, "", "hap");
                hapEngel = U.Yazi(iadeHaplar, "", "hap");
                hapIadeKayip = U.Yazi(iadeHaplar, "", "hap", "kotu");
                ui.Ipucu(iadeHaplar, () => Dolandiricilik.BugunOzet());
            }

            /// <summary>u277: seçili iade politikasının tek satırlık etkisi (ayrıntısı ipucunda).</summary>
            static string IadeKisa(int p) => p == 1 ? Dil.L("Fotoğraf iste: yalanların çoğu reddedilir")
                                           : p == 2 ? Dil.L("Hiç ödeme: para kalır, itibar düşer")
                                           : Dil.L("Hep öde: müşteri mutlu, dolandırıcı artar");

            Satir SatirKur(Order o)
            {
                var s = new Satir { o = o };
                s.kok = U.El(null, "kolon");
                s.satir = U.Tikla(U.El(s.kok, "satir-kart"), () => { if (!acik.Remove(s.o.id)) acik.Add(s.o.id); SatirYenile(s, s.o); });
                s.sure = U.Kalin(s.satir, "", "sure");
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

                // u280: açık sipariş: müşteri adı + adres, kısa haplar (bina, ürün, nakit), not, para hapları; formüller ipucunda
                s.ayrinti = U.El(s.kok, "ayrinti");
                s.musteri = U.Kalin(s.ayrinti, "", "kucuk");
                s.adres = U.Yazi(s.ayrinti, "", "minik", "soluk");
                s.notu = U.Yazi(s.ayrinti, "", "kucuk", "soluk");
                s.notu.style.unityFontStyleAndWeight = FontStyle.Italic;
                s.notu.style.marginTop = 4;
                s.haplar = U.HapSatiri(s.ayrinti);
                s.bina = U.Yazi(s.haplar, "", "hap");
                s.urunler = U.Yazi(s.haplar, "", "hap");
                ui.Ipucu(s.urunler, () => s.o != null ? s.o.ItemsText : "");
                s.nakit = U.Yazi(s.haplar, "", "hap", "uyari");
                ui.Ipucu(s.nakit, () => s.o != null && s.o.cashPay
                    ? Dil.F("Nakit: müşteri {0} verecek, tutar {1}, para üstü {2}.", Ft(s.o.cashGiven), Ft(s.o.CashAmount), Ft(s.o.CashChange)) : "");
                s.reddedenler = U.Yazi(s.haplar, "", "hap", "uyari");
                ui.Ipucu(s.reddedenler, () => s.o != null && s.o.shopQueue ? Dil.L("Önceki kurye dükkandaki sıra yüzünden bıraktı.")
                                                                         : Dil.L("Kuryeler kazancı beğenmedi: bonus çarpanı ya da boost kabul edilmesini kolaylaştırır."));
                s.paraHaplar = U.HapSatiri(s.ayrinti);
                s.sepet = U.Yazi(s.paraHaplar, "", "hap");
                s.komisyon = U.Yazi(s.paraHaplar, "", "hap");
                s.teslimUcret = U.Yazi(s.paraHaplar, "", "hap");
                ui.Ipucu(s.paraHaplar, () => UcretDokumu(s.o));
                U.Bolum(s.ayrinti, Dil.L("UYGUN KURYELER"));
                s.kuryeKap = U.El(s.ayrinti, "kolon");
                s.kuryeler = new U.Liste<Courier, Courier, KuryeSecim>(s.kuryeKap, c => c, c => KuryeSecimKur(s, c), k => k.kok,
                    (k, c) => KuryeSecimYenile(s, k));
                return s;
            }

            /// <summary>u280: gelirin dökümü (para haplarının ipucu): eskiden satırda görünen iki formül.</summary>
            static string UcretDokumu(Order o)
            {
                var eco = EconomyManager.I;
                if (o == null || eco == null) return "";
                return Dil.F("Sepet {0} · komisyon {1} + teslimat ücreti {2} = gelir {3}\n", Ft(o.basket), Ft(o.commissionIncome), Ft(o.deliveryFee), Ft(o.CompanyIncome)) +
                       Dil.F("Teslimat ücreti: taban {0} + {1} × {2} = {3}", Ft(o.feeBase), GameData.KmText(o.distance), Ft(eco.feePerKm), Ft(o.feeKm)) +
                       (o.feeWeather > 0 ? Dil.F(" + kötü hava {0}", Ft(o.feeWeather)) : "") +
                       (o.feeExtra > 0 ? Dil.F(" + ek {0} (kurye ücretini karşılamak için)", Ft(o.feeExtra)) : "");
            }

            /// <summary>u280: uygun kurye satırı: ad + araç (soluk), gerekirse küçük uyarı, sağda kâr ve Ata; kuryenin alacağı ipucunda.</summary>
            KuryeSecim KuryeSecimKur(Satir s, Courier c)
            {
                var k = new KuryeSecim { c = c };
                k.kok = U.Gecirgen(null, "satir");
                k.kok.style.minHeight = 30;
                k.yazi = U.Kalin(k.kok, "", "kucuk", "tek-satir");
                k.arac = U.Yazi(k.kok, "", "minik", "soluk", "esnek");
                k.arac.style.marginLeft = 6;
                k.uyari = U.Yazi(k.kok, "", "hap", "uyari");
                k.uyari.style.marginBottom = 0;
                k.kar = U.Kalin(k.kok, "", "kucuk");
                k.kar.style.marginRight = 8;
                k.ata = U.Dugme(k.kok, Dil.L("Ata"), () => { OrderManager.I.Assign(s.o, k.c, true); ui.UiSekmeyiYenile(); }, "kucuk-dg");
                ui.Ipucu(k.kok, () => KuryeIpucu(s.o, k.c));
                return k;
            }

            static string KuryeIpucu(Order o, Courier c)
            {
                var eco = EconomyManager.I;
                if (o == null || c == null || eco == null) return "";
                int pay = eco.CourierPay(c, o.distance);
                int courierGets = pay + CampaignManager.I.BoostAmount(pay);
                return Dil.F("{0} · kurye {1} · kâr +{2}{3}", c.ShortName, Ft(courierGets), Ft(eco.ProfitIf(o, c)),
                             c.LikesOffer(o, courierGets) ? "" : Dil.L(" · beğenmeyebilir"));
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
                bool begenmez = !c.LikesOffer(o, courierGets);
                bool olur = p >= need && !rejected;
                U.Metin(k.yazi, c.ShortName);
                U.Metin(k.arac, GameData.Vehicle(c.vehicle).name);
                U.Goster(k.uyari, rejected || (olur && begenmez));
                if (rejected) U.Metin(k.uyari, Dil.L("reddetti"));
                else if (olur && begenmez) U.Metin(k.uyari, Dil.L("beğenmeyebilir"));
                U.Metin(k.kar, p >= 0 ? $"+{Ft(p)}" : $"−{Ft(-p)}");
                U.Renk(k.kar, olur ? U.Iyi : p >= 0 ? U.Soluk : U.Kotu);
                U.Renk(k.yazi, olur ? U.YaziRengi : U.Soluk);
                k.ata.SetEnabled(olur);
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
                U.Metin(s.musteri, o.customerName);
                U.Metin(s.adres, o.AddressText);
                U.Goster(s.notu, !string.IsNullOrEmpty(o.customerNote));
                U.Metin(s.notu, $"“{o.customerNote}”");
                U.Metin(s.bina, o.BuildingText);
                U.Metin(s.urunler, Dil.F("{0} ürün", o.ItemCount));
                U.Goster(s.nakit, o.cashPay);
                if (o.cashPay) U.Metin(s.nakit, Dil.F("nakit · para üstü {0}", Ft(o.CashChange)));
                bool red = o.priceDeclines > 0 || o.shopQueue;
                U.Goster(s.reddedenler, red);
                if (red) U.Metin(s.reddedenler, o.shopQueue ? Dil.L("dükkanda sıra") : Dil.L("kazancı beğenmediler"));
                U.Metin(s.sepet, Dil.F("sepet {0}", Ft(o.basket)));
                U.Metin(s.komisyon, Dil.F("komisyon {0}", Ft(o.commissionIncome)));
                U.Metin(s.teslimUcret, Dil.F("teslimat {0}", Ft(o.deliveryFee)));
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
                if (om.otoAtamaKilitli) U.Metin(elleNot, Dil.F("Otomatik atama açılır: {0}.", om.OtoAtamaIlerleme));

                // özet şeridi
                int lostTotal = om.busyLostToday + om.lostToday + om.cancelledToday + om.heavyLostToday + om.menzilLostToday;
                int teslim = 0;
                foreach (var c in CourierManager.I.Couriers) teslim += c.deliveriesToday;
                U.Metin(hapBekleyen.sayi, om.Pending.Count.ToString());
                hapBekleyen.Durum(om.Pending.Count == 0 ? "" : om.IsBusy ? "kotu" : "uyari");
                U.Metin(hapYolda.sayi, om.Active.Count.ToString());
                U.Metin(hapTeslim.sayi, teslim.ToString());
                hapTeslim.Durum(teslim > 0 ? "iyi" : "");
                U.Metin(hapKayip.sayi, lostTotal.ToString());
                hapKayip.Durum(lostTotal > 0 ? "kotu" : "");
                iadePolitikasi.Yenile();
                U.Metin(iadeSatir.alt, IadeKisa(Dolandiricilik.Politika));
                U.Goster(iadeSatir.alt, true);
                karaListe.Yenile();
                bool akilli = UpgradeManager.I.SmartDispatch;
                U.Goster(karOncele.kok, akilli);
                if (akilli) karOncele.Yenile();
                U.Goster(basitAtama.kok, !akilli);
                // bugünkü iade / şaka hapları
                bool talep = Dolandiricilik.TalepBugun > 0, saka = Dolandiricilik.SahteBugun > 0, engel = Dolandiricilik.EngellenenBugun > 0, kayip = Dolandiricilik.KayipBugun > 0;
                U.Goster(iadeHaplar, talep || saka || engel);
                U.Goster(hapIade, talep);
                if (talep) U.Metin(hapIade, Dil.F("{0} iade", Dolandiricilik.TalepBugun));
                U.Goster(hapSaka, saka);
                if (saka) U.Metin(hapSaka, Dil.F("{0} şaka", Dolandiricilik.SahteBugun));
                U.Goster(hapEngel, engel);
                if (engel) U.Metin(hapEngel, Dil.F("{0} engellendi", Dolandiricilik.EngellenenBugun));
                U.Goster(hapIadeKayip, kayip);
                if (kayip) U.Metin(hapIadeKayip, "−" + Ft(Dolandiricilik.KayipBugun));
                U.Goster(yogunlukSerit, om.IsBusy);

                var ks = KurumsalSiparisler.I;
                bool kurumsalVar = ks != null && ks.Teklifler.Count > 0;
                U.Goster(kurumsalBaslik.parent, kurumsalVar);
                U.Goster(kurumsalNot, kurumsalVar);
                if (kurumsalVar)
                {
                    int egitimli = KuryeEgitim.Sayi(KuryeEgitim.Tur.Catering);
                    U.Metin(kurumsalNot, egitimli > 0 ? Dil.F("Catering eğitimli kurye: {0} (motor/araba). Zamanında teslim: prim, itibar, dükkan memnuniyeti.", egitimli)
                                                      : Dil.L("Catering eğitimli kuryen yok: Kuryeler > kart > Eğitim (motorlu ya da arabalı kurye)."));
                    kurumsal.Esitle(ks.Teklifler);
                }
                else kurumsal.Esitle(new List<KurumsalSiparisler.Teklif>());

                U.Metin(bekleyenBaslik, Dil.F("BEKLEYEN ({0})", om.Pending.Count));
                U.Goster(bekleyenBos, om.Pending.Count == 0);
                var gosterilen = om.Pending.Count > GosterMax ? om.Pending.GetRange(0, GosterMax) : om.Pending;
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
                U.Goster(yoldaBos, yoldakiler.Count == 0 && !robot);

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
