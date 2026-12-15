using System;
using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>
    /// Fatura döngüsünün arayüzü (u80): Finans > Özet'te sıradaki faturanın işlemleri ve kapalı "Faturalar" bölümü (liste, tecrübe);
    /// Finans > Diğer'de büyük hedefler, kartlar, tefeci, çift ya da hiç, iflas (u283). Yazıcı ile. u88: kâğıt fatura ve gün sonu UiMasa.cs'te, tecrübe harcama UiRozetPanosu.cs'te.
    /// </summary>
    public partial class GameUI
    {
        int kumarSecim = 1;   // 0: %10, 1: %25, 2: %50 (serbest kasanın)

        /// <summary>u283: fatura döngüsünün uzun açıklaması (Faturalar bölümünün ? rozeti).</summary>
        static string FaturaAciklamasi() =>
            (Dil.F("Kuruluş borcu: her hafta bir fatura gelir ve büyür ({0} fatura; 3. ve 5.'si büyük, {1}.'sı vergi dairesi). ", Faturalar.SonFatura, Faturalar.SonFatura) +
                     Dil.F("Borç bitince kira, sigorta, sunucu ve işletme giderleri her gece kesilmez, birikip her {0} günde bir İşletme faturası olur; ", Faturalar.Aralik) +
                     Dil.L("her ay başında o ana kadarki kârın geçici vergisi de fatura olarak gelir. Son günü geçen her faturaya tahsilatçı gelir: her gece ") +
                     Dil.F("dünkü kârının %{0:0}'sini keser, her gün %{1:0} artar ", Faturalar.TahsilatciTaban * 100f, Faturalar.TahsilatciArtis * 100f) +
                     Dil.F("(en çok %{0:0}); kesinti faturaya sayılmaz. {1} gün sonra haciz: kasa ", Faturalar.TahsilatciTavan * 100f, Faturalar.HacizGunu) +
                     Dil.L("yetiyorsa %10 cezayla alınır, yetmiyorsa tefeciden borç ya da iflas.\n\n") +
                     Dil.L("Faturaya ve banka taksitlerine ödenen her tam 50 € = 1 tecrübe puanı. İflas ya da şirket satışı döngüyü kapatır, ") +
                     Dil.L("puanlar kalıcı olur (kurulum ekranında rozetler ve marka geliştirmeleri). Her ödenen fatura bir kart seçtirir ve ") +
                     Dil.L("yeni özel sipariş türleri açar (işletme ve vergi faturaları kart seçtirmez).\n\n") +
                     Dil.F("Büyük hedefler tecrübe puanı verir; hepsi tamamlanınca ya da {0}. gün gelince oyunu kazanırsın.", BuyukHedefler.ZaferGunu));

        /// <summary>
        /// u283: Finans > Özet'te sıradaki faturanın işlemleri (öde, kâğıdı aç, tefeciden borç) ve tahsilatçı uyarısı.
        /// Yaklaşan ödemeler tablosunun hemen altında; faturanın tutarı ve günü o tabloda.
        /// </summary>
        void FaturaIslemleri(Yazici y)
        {
            var f = Faturalar.I;
            if (f == null || !Faturalar.Etkin) return;
            var e = EconomyManager.I;
            var s = f.Siradaki;
            if (f.Gecikmis != null)
            {
                y.Uyari(Dil.F("Tahsilatçı: bu gece dünkü kârının %{0:0}'ini alacak · ", f.TahsilatciBuGece * 100f) +
                        Dil.F("bu döngüde aldığı {0}. Faturayı ödeyince durur.", Ft(f.TahsilatciKesilen)));
            }
            if (s == null) return;
            y.SatirBasla();
            var ss = s;
            y.Dugme(Dil.F("Faturayı öde ({0})", Ft(s.Kalan)), () => f.Ode(ss), e.FreeCash >= s.Kalan, "vurgu");
            y.Dugme(Dil.L("Faturayı aç"), () => FaturaKagidiniAc(ss.no), true, "kucuk-dg");   // u88: kâğıt fatura
            if (e.FreeCash < s.Kalan && f.TefeciAcik(s.Kalan - Math.Max(0L, e.FreeCash)))
            {
                long t = f.TefeciTeklif(s.Kalan - Math.Max(0L, e.FreeCash));
                y.Dugme(Dil.F("{0}'den {1} borç al", Faturalar.Tefeci, Ft(t)), () => AskConfirm(Dil.L("Tefeciden borç"),
                    Dil.F("{0} {1} verir; geri ödemen {2}. Ödeyene kadar her gece dünkü kârının ", Faturalar.Tefeci, Ft(t), Ft(f.TefeciGeriOdeme(t))) +
                    Dil.L("%5–10'unu payı olarak alır (borçtan düşmez); iki haftayı geçerse payı ikiye katlanır."),
                    Dil.L("Al"), () => f.TefecidenAl(t)), true, "kucuk-dg");
            }
            y.SatirBitir();
        }

        /// <summary>u283: Finans > Özet'te kapalı "Faturalar" bölümü: döngü sayıları, özel sipariş türleri, fatura listesi.</summary>
        void FaturaAyrintisi(Yazici y)
        {
            var f = Faturalar.I;
            if (f == null || !Faturalar.Etkin) return;
            var s = f.Siradaki;
            int acik = 0;
            foreach (var x in f.Liste) if (!x.kapandi) acik++;
            string baslik = f.Ozgur ? Dil.L("Faturalar · kuruluş borcu bitti") : Dil.L("Faturalar · kuruluş borcu");
            if (y.KatlanirBasla("finans-fatura", baslik, Dil.F("{0} açık · {1} ödendi", acik, f.OdenenSayi), FaturaAciklamasi()))
            {
                y.KutularBasla();
                if (f.Ozgur)
                    y.Kutu(Dil.L("Biriken işletme gideri"), Ft(f.BirikenIsletme), Dil.F("fatura {0} gün sonra", Mathf.Max(0, f.SonrakiIsletmeGunu - GameClock.I.CompanyDay)), null,
                           Dil.L("Kira, abonelikler, sigorta ve işletme kalemleri her gece gidere yazılır (kâr ve vergi aynı) ama kasadan haftalık faturayla çıkar."));
                y.Kutu(Dil.L("Bu döngüde ödenen"), Ft(f.OdenenDongu), Dil.F("{0} fatura", f.OdenenSayi), null,
                       Dil.L("Banka kredisi taksitleri dahil. İflas ya da satışta tecrübe puanına çevrilir (tam 50 €'lar)."));
                y.Kutu(Dil.L("Bekleyen tecrübe"), $"+{f.BekleyenTecrube}", Dil.F("kalıcı: {0} · {1}. döngü", Tecrube.Veri.puan, Tecrube.Veri.dongu), U.Iyi,
                       Dil.L("İflas ya da satışta kalıcı olur. Cepte kalan para sayılmaz."));
                y.KutularBitir();
                if (OzelSiparisler.AcikTur > 0)
                    y.Kucuk(Dil.F("Açık özel sipariş türleri: {0}", string.Join(", ", OzelSiparisler.Adlar, 0, OzelSiparisler.AcikTur)) +
                            (OzelSiparisler.BugunGelen > 0 ? Dil.F(" · bugün {0} geldi, {1} geç", OzelSiparisler.BugunGelen, OzelSiparisler.BugunGec) : ""));
                for (int i = f.Liste.Count - 1; i >= 0; i--)
                {
                    var x = f.Liste[i];
                    string durum = x.kapandi ? Dil.L("ödendi") : f.KalanGun(x) < 0 ? Dil.F("{0} gün gecikti", -f.KalanGun(x)) : Dil.F("{0} gün", f.KalanGun(x));
                    y.Tablo(new[] { $"{x.no}. {x.ad}", Ft(x.tutar), durum }, false, null,
                            new Color?[] { x.buyuk || x.son ? U.Uyari : (Color?)null, null, x.kapandi ? U.Iyi : f.KalanGun(x) <= 1 ? U.Kotu : (Color?)null });
                }
                if (!f.Ozgur)
                    y.Not(Dil.F("Gelecek faturalar: {0}, ", Ft(Faturalar.TutarFor(Mathf.Min(Faturalar.SonFatura, (s != null && s.no <= Faturalar.SonFatura ? s.no : f.BorcOdenen) + 1)))) +
                          $"{Ft(Faturalar.TutarFor(Mathf.Min(Faturalar.SonFatura, (s != null && s.no <= Faturalar.SonFatura ? s.no : f.BorcOdenen) + 2)))}...");
            }
            y.KatlanirBitir();
        }

        /// <summary>
        /// u283: fatura döngüsünün geri kalanı Finans > Diğer'de: büyük hedefler, kartlar, tefeci, çift ya da hiç, iflas
        /// (eskiden Özet'teki faturalar kartının içindeydi). Hepsi katlanır bölüm; başlıkta kısa durum.
        /// </summary>
        void FaturaDigerleri(Yazici y)
        {
            var f = Faturalar.I;
            if (f == null || !Faturalar.Etkin) return;
            var e = EconomyManager.I;
            // u126: büyük hedefler
            var hy = new System.Text.StringBuilder(Dil.F("Her biri bir kez tecrübe puanı verir (döngü kapanınca kalıcı). Hepsi tamamlanınca ya da {0}. gün ", BuyukHedefler.ZaferGunu) +
                                                   Dil.F("batmadan gelirse oyunu kazanırsın (bugün {0}. gün).", GameClock.I.CompanyDay));
            foreach (var h in BuyukHedefler.Liste) hy.Append($"\n• {h.ad}: {h.aciklama}");
            if (y.KatlanirBasla("finans-buyuk-hedef", Dil.L("Büyük hedefler"),
                                $"{BuyukHedefler.TamamSayisi} / {BuyukHedefler.Liste.Count}" + (BuyukHedefler.Zafer ? Dil.L(" · kazandın") : ""), hy.ToString()))
            foreach (var h in BuyukHedefler.Liste)
            {
                // değer kısa kalsın: uzun değer anahtar sütununu daraltıyor, ad harf harf alt alta diziliyordu
                bool tm = BuyukHedefler.Tamam(h.id);
                y.KV((tm ? "✓ " : "") + h.ad, tm ? Dil.F("tamam · {0} · +{1}", BuyukHedefler.TarihOf(h.id), h.puan)
                                                 : $"{(h.ilerleme != null ? h.ilerleme() : "")} · +{h.puan}", tm ? U.Iyi : (Color?)null);
            }
            y.KatlanirBitir();

            // Kartlar
            if (f.Kartlar.Count > 0)
            {
                if (y.KatlanirBasla("finans-kartlar", Dil.L("Kartlar"), f.Kartlar.Count.ToString(), Dil.L("Fatura ödeyince seçtiğin kartlar. Kalıcı kartlar döngü bitene kadar sürer.")))
                    foreach (var k in f.Kartlar)
                        y.KV(f.KartAdi(k), f.KartAciklama(k) + (k.bitis > 0 ? Dil.F(" · {0} gün kaldı", Mathf.Max(0, k.bitis - GameClock.I.CompanyDay + 1)) : ""));
                y.KatlanirBitir();
            }
            if (Tecrube.Var(Rozet.DakikOdeyici) || Tecrube.Var(Rozet.ErkenKus))
                y.Kucuk(Dil.F("Erken ödeme: bu döngüde {0} gün erken ödedin", f.ErkenGun) +
                        (Tecrube.Var(Rozet.DakikOdeyici) ? Dil.F(" · kurye hızı +%{0}", Mathf.Min(15, f.ErkenGun)) : "") +
                        (Tecrube.Var(Rozet.ErkenKus) ? Dil.F(" · sipariş +%{0}", Mathf.Min(20, (f.ErkenGun / 4) * 2)) : ""));

            // Tefeci
            bool tefeciAcik = y.KatlanirBasla("finans-tefeci", Dil.F("Tefeci {0}", Faturalar.Tefeci), f.TefeciBorc > 0 ? Ft(f.TefeciBorc) : null,
                                              Dil.L("Hızlı ama pahalı para: %10 faiz (Tefecinin dostu rozetiyle %5), borç sürdükçe her gece dünkü kârın %5–10'u ") +
                                              Dil.L("payı olarak gider (borçtan düşmez), 14 günü geçince pay ikiye katlanır. Borcu ödeyince 5 gün yeniden vermez."));
            if (!tefeciAcik) { }
            else if (f.TefeciBorc > 0)
            {
                y.KV(Dil.L("Borç"), Dil.F("{0} (aldığın {1}) · günlük pay %{2:0} · bugüne kadar {3}", Ft(f.TefeciBorc), Ft(f.TefeciAnapara), f.TefeciPayi * 100f, Ft(f.TefeciKesilen)), U.Uyari);
                y.Dugme(Dil.F("Borcu kapat ({0})", Ft(f.TefeciBorc)), () => f.TefeciyeOde(), e.FreeCash >= f.TefeciBorc, "kucuk-dg");
            }
            else if (!f.TefeciMusait) y.Kucuk(Dil.F("{0} şimdilik borç vermiyor (birkaç gün sonra).", Faturalar.Tefeci));
            else
            {
                long t = f.TefeciSinir;
                y.Kucuk(Dil.F("En çok {0} verir (son 7 günün ortalama kârının 5 katı).", Ft(t)));
                y.Dugme(Dil.F("{0} borç al (geri ödeme {1})", Ft(t), Ft(f.TefeciGeriOdeme(t))), () => AskConfirm(Dil.L("Tefeciden borç"),
                    Dil.F("{0} {1} verir; geri ödemen {2}. Ödeyene kadar her gece dünkü kârının %5–10'u gider.", Faturalar.Tefeci, Ft(t), Ft(f.TefeciGeriOdeme(t))),
                    Dil.L("Al"), () => f.TefecidenAl(t)), true, "kucuk-dg");
            }
            y.KatlanirBitir();
            if (f.TefeciBorc > 0) y.Uyari(Dil.F("Tefeci borcu: {0}", Ft(f.TefeciBorc)));

            // Kumar
            bool kumarAcik = y.KatlanirBasla("finans-kumar", Dil.L("Çift ya da hiç"), f.KumarBugunOynandi ? Dil.L("Bugün oynadın. Yarın yine.") : null,
                                             Dil.F("Günde bir kez: yazı gelirse bahsin iki katı, tura gelirse hiç. Kazanma şansı %{0:0}.", f.KumarSansi * 100f));
            if (!kumarAcik) { }
            else if (f.KumarBugunOynandi) y.Kucuk(Dil.L("Bugün oynadın. Yarın yine."));
            else
            {
                long serbest = Math.Max(0L, e.FreeCash);
                float[] oran = { 0.10f, 0.25f, 0.50f };
                y.Secim(new[] { "%10", "%25", "%50" }, kumarSecim, i => kumarSecim = i);
                long bahis = (long)(serbest * oran[Mathf.Clamp(kumarSecim, 0, 2)]) / 4000 * 4000;
                y.Dugme(Dil.F("Yazı tura at ({0})", Ft(bahis)), () => AskConfirm(Dil.L("Çift ya da hiç"),
                    Dil.F("{0} ortaya konacak. %{1:0} ihtimalle iki katı geri gelir, yoksa gider.", Ft(bahis), f.KumarSansi * 100f),
                    Dil.L("At"), () => f.CiftYaDaHic(bahis)), bahis > 0, "kucuk-dg");
            }
            if (kumarAcik && f.KumarKazanc + f.KumarKayip > 0)
                y.Kucuk(Dil.F("Bu döngüde {0} kazandın, {1} kaybettin · net {2}{3}", f.KumarKazanc, f.KumarKayip, (f.KumarNet >= 0 ? "+" : "−"), Ft(Math.Abs(f.KumarNet))));
            y.KatlanirBitir();

            // İflas (u82: ilk zorunlu iflastan sonra açılır)
            if (!Tecrube.Veri.elleIflas) return;
            if (y.KatlanirBasla("finans-iflas", Dil.L("İflas"), null,
                                Dil.L("Döngüyü kendin kapatabilirsin: bu döngüde faturalara ödediğin para tecrübe puanı olur, şirket ve kayıt silinir, ") +
                                Dil.L("kurulum ekranında puanları harcayıp yeni bir şirketle daha güçlü başlarsın. Faturalar artık yetişmiyorsa erken iflas iyi bir hamledir.")))
            {
                y.SatirBasla();
                y.Dugme(Dil.F("İflas et (+{0} tecrübe puanı)", f.BekleyenTecrube), () => AskConfirm(Dil.L("İflas et"),
                    Dil.F("{0} kapanacak, kayıt silinecek. Bu döngüde faturalara {1} ödedin: +{2} tecrübe puanı ", CompanyProfile.Name, Ft(f.OdenenDongu), f.BekleyenTecrube) +
                    Dil.F("kalıcı olur (toplam {0}).", Tecrube.Veri.puan + f.BekleyenTecrube),
                    Dil.L("Evet, iflas et"), () => f.IflasEt(false)), true, "kucuk-dg tehlike");
                y.SatirBitir();
            }
            y.KatlanirBitir();
        }
    }
}
