using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Gelişim (geliştirmeler) ve Hedefler pencereleri (UI Toolkit).
    /// Geliştirme kartı: ad ve seviye noktaları · şu anki etkisi · sonraki seviye ve ek günlük gider · tek "Yükselt — bedel" düğmesi.
    /// Kilitliyse nedeni turuncu tek satır. Uzun açıklama "?" yerine kartın başlığına gelince.
    /// </summary>
    public partial class GameUI
    {
        class UiGelisim : UiSekme
        {
            Label kasa, fiyat, hesaplar, gider;
            Label bKar, bCarpan, bDeger, bMarka, bEngel;
            Button bSat;
            readonly List<Kart> kartlar = new List<Kart>();

            class Kart
            {
                public UpgradeDef d;
                public VisualElement kok, seviyeler;
                public Label ad, seviyeAd, simdi, sonraki, kilit;
                public Button yukselt, kucult;
            }

            /// <summary>Gelişim sekmesi = gelişim ağacı (tam ekran). Bu kart listesi ağacın altında kalır.</summary>
            public override void Acildi() { }   // u284: ağaç sekme seçilince UiAgacYenile'de açılır (pencere bu sekmede gösterilmez)

            protected override void Kur()
            {
                var bilgi = U.El(kok, "bilgi-kutusu");
                var s1 = U.El(bilgi, "satir");
                kasa = U.Kalin(U.El(s1, "kolon", "esnek"), "", "buyuk");
                U.Yazi(kasa.parent, Dil.L("Harcanabilir para"), "minik", "soluk");
                gider = U.Kalin(U.El(s1, "kolon", "esnek"), "", "buyuk");
                U.Yazi(gider.parent, Dil.L("Günlük toplam gider"), "minik", "soluk");
                hesaplar = U.Kalin(U.El(s1, "kolon", "esnek"), "", "buyuk");
                U.Yazi(hesaplar.parent, Dil.L("Kurye hesapları"), "minik", "soluk");
                fiyat = U.Yazi(bilgi, "", "minik", "soluk");
                fiyat.style.marginTop = 6;
                ui.Ipucu(bilgi, Dil.L("Her geliştirmenin kurulum bedeli ve günlük gideri var. Sadece gerçekten gerektiğinde yükselt. ") +
                                Dil.L("Büyük platform paketleri şehir büyüdükçe, tesisler ise merkez ofis büyüdükçe açılır. İşletme gideri olanları küçültebilirsin ") +
                                Dil.L("(kurulum bedeli geri gelmez). Fiyatlar sabit: şirket büyüdükçe aynı geliştirme sana daha ucuz gelir."));

                // Büyüme: çarpanlar, şirket değeri ve satış (prestij)
                var bk = U.El(kok, "kart");
                U.Kalin(bk, Dil.L("Büyüme ve şirket değeri"), "buyuk");
                bKar = U.Yazi(bk, "", "kucuk");
                bKar.style.marginTop = 4;
                bCarpan = U.Yazi(bk, "", "kucuk");
                bCarpan.style.marginTop = 2;
                bDeger = U.Yazi(bk, "", "kucuk");
                bDeger.style.marginTop = 6;
                bMarka = U.Yazi(bk, "", "minik", "soluk");
                bMarka.style.marginTop = 3;
                bEngel = U.Yazi(bk, "", "kilit-yazi");
                var bd = U.El(bk, "satir");
                bd.style.marginTop = 8;
                bSat = U.Dugme(bd, "", () =>
                {
                    long deger = Marka.SirketDegeri;
                    long p = Marka.SatisTecrubesi;
                    string sonraki = Marka.Sehirler[Mathf.Min(Marka.Veri.satilan + 1, Marka.Sehirler.Length - 1)];
                    ui.AskConfirm(Dil.L("Şirketi sat"),
                        Dil.F("{0} {1} değerle satılacak. Karşılığında {2} tecrübe puanı kazanırsın (satış + bu döngüde ödenen faturalar). ", CompanyProfile.Name, Ft(deger), p) +
                        Dil.F("Bu oyun biter ve kaydı silinir; {0} şehrinde yeni bir şirketle baştan başlarsın. Tecrübe puanlarını kurulum ekranında ", sonraki) +
                        Dil.L("rozetlere ve kalıcı geliştirmelere harcarsın (sermaye, sipariş, kurye ağı, komisyon, indirimli geliştirme, hazır otomasyon). ") +
                        Dil.L("Ayrıca her satılan şirket komisyon gelirini kalıcı olarak %5 artırır."),
                        Dil.L("Evet, sat ve yeni şehre geç"), () =>
                        {
                            int alinan = Marka.Sat();
                            if (alinan > 0) ui.deferred = () => GameBootstrap.Restart();
                        });
                }, "ilk");

                foreach (var d in UpgradeManager.Defs)
                {
                    var k = new Kart { d = d };
                    var kind = d.kind;
                    k.kok = U.El(kok, "kart");
                    var ust = U.El(k.kok, "satir");
                    k.ad = U.Kalin(ust, d.name, "buyuk", "esnek", "tek-satir");
                    ui.Ipucu(k.ad, () => d.summary);
                    k.ad.pickingMode = PickingMode.Position;
                    k.seviyeler = U.Seviyeler(ust, 0, d.MaxLevel, UITheme.AccentCizgi);
                    k.seviyeAd = U.Yazi(k.kok, "", "kucuk", "soluk");
                    k.seviyeAd.style.marginTop = 2;
                    k.simdi = U.Yazi(k.kok, "", "kucuk");
                    k.simdi.style.marginTop = 4;
                    k.sonraki = U.Yazi(k.kok, "", "minik", "soluk");
                    k.sonraki.style.marginTop = 3;
                    k.kilit = U.Yazi(k.kok, "", "kilit-yazi");
                    var dug = U.El(k.kok, "satir");
                    dug.style.marginTop = 8;
                    k.yukselt = U.Dugme(dug, "", () =>
                    {
                        var up = UpgradeManager.I;
                        int lv = up.Level(kind);
                        int cost = up.NextCost(kind);
                        if (cost < 0) return;
                        string what = $"{d.name}: {d.LevelText(lv + 1)}";
                        int daily = d.DailyAt(lv + 1);
                        ui.ConfirmIfExpensive(cost, Dil.L("Geliştirme"),
                            Dil.F("{0}. Kurulum {1}, sonra günlük {2} gider. Serbest kasan {3}. Kurulum bedeli geri gelmez.", what, Ft(cost), Ft(daily), Ft(EconomyManager.I.FreeCash)),
                            () => up.Buy(kind));
                    }, "ilk");
                    U.Gecirgen(dug, "bosluk");
                    k.kucult = U.Dugme(dug, "", () =>
                    {
                        var up = UpgradeManager.I;
                        int lv = up.Level(kind);
                        if (lv <= 0) return;
                        string what = $"{d.name}: {d.levelNames[lv]} → {d.levelNames[lv - 1]}";
                        ui.AskConfirm(Dil.L("Geliştirmeyi küçült"),
                            Dil.F("{0}. Günlük gider azalır ama kurulum bedeli geri gelmez; tekrar yükseltmek için yeniden ödersin.", what),
                            Dil.L("Evet, küçült"), () => up.Downgrade(kind));
                    }, "kucuk-dg");
                    kartlar.Add(k);
                }
            }

            public override void Yenile()
            {
                var up = UpgradeManager.I;
                var e = EconomyManager.I;
                if (up == null || e == null) return;
                U.Metin(kasa, Ft(e.FreeCash));
                U.Metin(gider, Ft(up.TotalDailyCost));
                U.Metin(hesaplar, $"{CourierManager.I.Couriers.Count}/{up.CourierCap}");
                long ort = Buyume.OrtalamaNet(7);
                float eg = Buyume.Egilim;
                U.Metin(bKar, Dil.F("Günlük kâr (7 gün ort.): {0}{1}", (ort < 0 ? "−" : "+"), Ft(System.Math.Abs(ort))) +
                              (Mathf.Abs(eg) > 0.05f ? Dil.F(" · son 3 gün %{0:0} {1}", Mathf.Abs(eg) * 100f, (eg > 0 ? Dil.L("yükselişte") : Dil.L("düşüşte"))) : ""));
                U.Renk(bKar, ort < 0 ? U.Kotu : U.YaziRengi);
                U.Metin(bCarpan, Buyume.CarpanAciklama);
                long deger = Marka.SirketDegeri;
                int puan = Marka.PuanFor((long)(deger * Marka.Pay));
                U.Metin(bDeger, Dil.F("Şirketin değeri {0} · satarsan {1} tecrübe puanı", Ft(deger), Marka.SatisTecrubesi));
                bool markaVar = Marka.Veri.satilan > 0 || Marka.Veri.puan > 0;
                U.Metin(bMarka, (markaVar ? Dil.F("Marka: {0}. ", Marka.Ozet) : "") +
                                Dil.F("Şehir: {0}. Değer = 7 günlük ort. kâr × 90 + serbest kasa + dükkanlar + bölgeler − kalan kredi.", Marka.SehirAdi));
                string engel = Marka.SatisEngeli;
                U.Goster(bEngel, engel.Length > 0);
                if (engel.Length > 0) U.Metin(bEngel, Dil.F("Satış için: {0}.", engel));
                U.Goster(bSat, engel.Length == 0);
                if (engel.Length == 0) U.Metin(bSat, Dil.F("Şirketi sat — {0} tecrübe puanı", Marka.SatisTecrubesi));

                bool carpan = Denge.FiyatCarpani > 1f;
                U.Goster(fiyat, carpan);
                if (carpan) U.Metin(fiyat, Dil.F("Fiyat seviyesi ×{0:0.00}: son 14 günün ortalama gelirine göre (şirket büyüdükçe tedarikçiler de fiyat artırır).", Denge.FiyatCarpani));

                foreach (var k in kartlar)
                {
                    var d = k.d;
                    var kind = d.kind;
                    int lv = up.Level(kind);
                    bool gizli = !Sade.Hijyen && kind == UpgradeKind.Hijyen && lv == 0;
                    U.Goster(k.kok, !gizli);
                    if (gizli) continue;
                    U.SeviyeAyarla(k.seviyeler, lv, d.MaxLevel, UITheme.AccentCizgi);
                    U.Metin(k.seviyeAd, $"{d.levelNames[lv]} ({lv}/{d.MaxLevel})");
                    int dailyNow = up.DailyCost(kind);
                    U.Metin(k.simdi, d.effect(lv) + (dailyNow > 0 ? Dil.F(" · günlük {0}", Ft(dailyNow)) : ""));

                    int cost = up.NextCost(kind);
                    bool maks = cost < 0;
                    U.Goster(k.sonraki, !maks);
                    string kilit = maks ? "" : up.LockReason(kind);
                    U.Goster(k.kilit, kilit.Length > 0);
                    if (!maks)
                    {
                        int dailyNext = d.DailyAt(lv + 1);
                        U.Metin(k.sonraki, Dil.F("Sonraki: {0} · günlük {1}", d.LevelText(lv + 1), Ft(dailyNext)) +
                                           (dailyNext > dailyNow ? Dil.F(" (+{0}/gün)", Ft(dailyNext - dailyNow)) : ""));
                        if (kilit.Length > 0) U.Metin(k.kilit, Dil.F("Kilitli: {0}. (Kurulum {1})", kilit, Ft(cost)));
                    }
                    bool alinir = !maks && !up.IsLocked(kind);
                    U.Goster(k.yukselt, alinir);
                    if (alinir)
                    {
                        U.Metin(k.yukselt, Dil.F("Yükselt — {0}", Ft(cost)));
                        k.yukselt.SetEnabled(e.FreeCash >= cost);
                        U.Zemin(k.yukselt, e.FreeCash >= cost ? UITheme.Accent : U.Ton(0.08f));
                        U.Renk(k.yukselt, e.FreeCash >= cost ? UITheme.AccentText : U.YaziRengi);
                    }
                    bool kucultur = lv > 0 && d.canDowngrade && d.DailyAt(lv) > d.DailyAt(lv - 1);
                    U.Goster(k.kucult, kucultur);
                    if (kucultur)
                    {
                        string block = up.DowngradeBlock(kind);
                        k.kucult.SetEnabled(block.Length == 0);
                        U.Metin(k.kucult, block.Length == 0 ? Dil.F("Küçült (−{0}/gün)", Ft(d.DailyAt(lv) - d.DailyAt(lv - 1))) : Dil.F("Küçültülemez: {0}", block));
                    }
                }
            }
        }

        class UiHedefler : UiSekme
        {
            Label baslik, toplam;
            VisualElement kap;
            VisualElement sezonKart;
            Label sezonAd, sezonSayi, sezonAlt;
            U.Cubuk sezonCubuk;
            U.OzetHap hapTamam, hapGun, hapOdul;
            // u312: kart = başlık satırı (ad + ödül hapı), çubuk ve altında ilerleme yazısı; tamamlananlar sona ve soluk
            readonly List<(VisualElement kok, Label ad, Label odul, U.Cubuk cubuk, Label sayi)> satirlar =
                new List<(VisualElement, Label, Label, U.Cubuk, Label)>();
            readonly List<int> sira = new List<int>();

            protected override void Kur()
            {
                // u312: önce bir bakışta özet (tamamlanan, kalan gün, ödül)
                var ozet = U.OzetSeridi(kok);
                hapTamam = U.OzetHapEkle(ozet, Dil.L("TAMAMLANAN"));
                hapGun = U.OzetHapEkle(ozet, Dil.L("KALAN GÜN"));
                hapOdul = U.OzetHapEkle(ozet, Dil.L("KAZANILAN ÖDÜL"));
                hapOdul.kok.AddToClassList("son");
                ui.Ipucu(hapOdul.kok, () =>
                {
                    var gm = GoalManager.I;
                    if (gm == null) return "";
                    long kazanilan = 0, toplamOdul = 0;
                    foreach (var g in gm.Goals) { toplamOdul += g.reward; if (g.done) kazanilan += g.reward; }
                    return Dil.F("Bu hafta {0} / {1} ödül alındı · bugüne kadar {2} hedef tamamlandı.", Ft(kazanilan), Ft(toplamOdul), gm.completedTotal);
                });

                // Sezonluk etkinlik: aktifse ilerlemesi, 7 gün içinde başlayacaksa duyurusu (SezonEtkinlikleri)
                sezonKart = U.El(kok, "kart");
                sezonKart.style.marginBottom = 10;
                var su = U.El(sezonKart, "satir");
                sezonAd = U.Kalin(su, "", "esnek");
                sezonSayi = U.Yazi(su, "", "kucuk", "soluk");
                sezonCubuk = U.CubukEkle(sezonKart, 0f, UITheme.AccentCizgi);
                sezonCubuk.kok.style.marginTop = 6;
                sezonAlt = U.Yazi(sezonKart, "", "minik", "soluk");
                sezonAlt.style.marginTop = 5;
                U.Goster(sezonAlt, false);   // u282: uzun açıklama kartın ipucunda
                ui.Ipucu(sezonKart, () => sezonAlt.text);
                baslik = U.Bolum(kok, "");
                // u282: açıklama görünür paragraf değil: başlığın "?" rozetinde
                var rozet = U.Kalin(baslik.parent, "?", "yardim-rozet");
                ui.Ipucu(rozet, Dil.L("Her pazartesi 6 yeni hedef gelir. Tamamladığın hedefin ödülü hemen kasaya girer. ") +
                                Dil.L("Hedefler şirketinin büyüklüğüne göre seçilir; yarım kalan hedef için ceza yok."));
                kap = U.El(kok, "kolon");
                toplam = U.Yazi(kok, "", "kucuk", "soluk");
                toplam.style.marginTop = 6;
            }

            public override void Yenile()
            {
                var gm = GoalManager.I;
                if (gm == null) return;
                SezonYenile();
                int tamam = 0;
                long kazanilan = 0;
                foreach (var g in gm.Goals) if (g.done) { tamam++; kazanilan += g.reward; }
                U.Metin(hapTamam.sayi, $"{tamam} / {gm.Goals.Count}");
                hapTamam.Durum(gm.Goals.Count > 0 && tamam == gm.Goals.Count ? "iyi" : null);
                U.Metin(hapGun.sayi, gm.DaysLeft.ToString());
                hapGun.Durum(gm.DaysLeft <= 1 && tamam < gm.Goals.Count ? "uyari" : null);
                U.Metin(hapOdul.sayi, Ft(kazanilan));
                hapOdul.Durum(kazanilan > 0 ? "iyi" : null);

                U.Metin(baslik, Dil.L("BU HAFTANIN HEDEFLERİ"));
                while (satirlar.Count < gm.Goals.Count)
                {
                    var kok = U.El(kap, "kart");
                    var ust = U.El(kok, "satir");
                    var ad = U.Kalin(ust, "", "esnek");
                    var odul = U.Yazi(ust, "", "hap");
                    odul.style.marginBottom = 0;
                    var cb = U.CubukEkle(kok, 0f, UITheme.AccentCizgi);
                    cb.kok.style.marginTop = 8;
                    var sayi = U.Yazi(kok, "", "minik", "soluk");
                    sayi.style.marginTop = 4;
                    satirlar.Add((kok, ad, odul, cb, sayi));
                }
                // tamamlananlar sona (kartlar yerinde kalır, sıra değişince görünür sıra değişir)
                sira.Clear();
                for (int i = 0; i < gm.Goals.Count; i++) if (!gm.Goals[i].done) sira.Add(i);
                for (int i = 0; i < gm.Goals.Count; i++) if (gm.Goals[i].done) sira.Add(i);
                for (int i = 0; i < satirlar.Count; i++)
                {
                    var (kok, ad, odul, cb, sayi) = satirlar[i];
                    bool vr = i < sira.Count;
                    U.Goster(kok, vr);
                    if (!vr) continue;
                    var g = gm.Goals[sira[i]];
                    U.Metin(ad, (g.done ? "✓ " : "") + g.Title);
                    U.Renk(ad, g.done ? U.Iyi : U.YaziRengi);
                    kok.style.opacity = g.done ? 0.7f : 1f;
                    U.Metin(sayi, g.done ? Dil.L("tamamlandı") : g.ProgressText);
                    cb.Ayarla(g.Progress01, g.done ? U.Iyi : UITheme.AccentCizgi);
                    U.Metin(odul, g.done ? Dil.L("ödül alındı") : "+" + Ft(g.reward) + (g.reputation > 0f ? Dil.L(" · itibar") : ""));
                    odul.EnableInClassList("iyi", g.done);
                }
                U.Metin(toplam, Dil.F("Bugüne kadar tamamlanan hedef: {0}", gm.completedTotal));
            }

            void SezonYenile()
            {
                var se = SezonEtkinlikleri.I;
                var a = se != null ? se.Aktif : null;
                int bas = 0;
                var y = a == null && se != null ? se.Yaklasan(out bas) : null;
                U.Goster(sezonKart, a != null || y != null);
                if (a != null)
                {
                    bool gercek = se.GercekTakvimde(a);
                    U.Metin(sezonAd, Dil.F("ETKİNLİK · {0}", a.ad) + (gercek ? Dil.L(" · gerçek takvimde de!") : ""));
                    if (se.hedefli)
                    {
                        float v = se.hedefTeslimat > 0 ? Mathf.Clamp01(se.BugunkuTeslimat / (float)se.hedefTeslimat) : 0f;
                        U.Metin(sezonSayi, Dil.F("{0} / {1} teslimat · {2} gün", se.BugunkuTeslimat, se.hedefTeslimat, se.KalanGun));
                        sezonCubuk.Ayarla(v, v >= 1f ? U.Iyi : UITheme.AccentCizgi);
                        U.Goster(sezonCubuk.kok, true);
                        U.Metin(sezonAlt, Dil.F("İptal + kaçan en fazla %{0:0}. Ödül: para, itibar, kalıcı +%1 komisyon", se.kayipSiniri * 100f) +
                                          (gercek ? " (×1,5)" : "") + (se.kampanya ? Dil.L(" · kampanya yayında") : "") + (se.prim ? Dil.L(" · kurye primi") : "") + ".");
                    }
                    else
                    {
                        U.Metin(sezonSayi, Dil.F("{0} gün", se.KalanGun));
                        U.Goster(sezonCubuk.kok, false);
                        U.Metin(sezonAlt, Dil.L("Şirket yeni kurulduğu için hedefi yok: sadece talep değişiyor. ") + a.aciklama);
                    }
                }
                else if (y != null)
                {
                    U.Metin(sezonAd, Dil.F("YAKLAŞAN ETKİNLİK · {0}", y.ad));
                    U.Metin(sezonSayi, Dil.F("{0} gün sonra · {1} gün", bas - GameClock.I.Day, y.gun));
                    U.Goster(sezonCubuk.kok, false);
                    U.Metin(sezonAlt, y.aciklama + Dil.L(" Başlamadan 3 gün önce hazırlık kartı gelir."));
                }
            }
        }
    }
}
