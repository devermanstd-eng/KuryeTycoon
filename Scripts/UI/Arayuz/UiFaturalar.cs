using System;
using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>
    /// Fatura döngüsünün arayüzü (u80): Finans > Özet'te faturalar kartı (sıradaki fatura, ödeme, liste, tecrübe, aktif kartlar,
    /// tefeci, çift ya da hiç, iflas). Yazıcı ile. u88: kâğıt fatura ve gün sonu UiMasa.cs'te, tecrübe harcama UiRozetPanosu.cs'te.
    /// </summary>
    public partial class GameUI
    {
        bool faturaListesi;
        int kumarSecim = 1;   // 0: %10, 1: %25, 2: %50 (serbest kasanın)

        void FaturalarKarti(Yazici y)
        {
            var f = Faturalar.I;
            if (f == null || !Faturalar.Etkin) return;
            var e = EconomyManager.I;
            y.KartBasla();
            y.Baslik(f.Ozgur ? "Faturalar · kuruluş borcu bitti" : "Faturalar · kuruluş borcu");
            y.Yardim($"Kuruluş borcu: her hafta bir fatura gelir ve büyür ({Faturalar.SonFatura} fatura; 3. ve 5.'si büyük, {Faturalar.SonFatura}.'sı vergi dairesi). " +
                     $"Borç bitince kira, sigorta, sunucu ve işletme giderleri her gece kesilmez, birikip her {Faturalar.Aralik} günde bir İşletme faturası olur; " +
                     "her ay başında o ana kadarki kârın geçici vergisi de fatura olarak gelir. Son günü geçen her faturaya tahsilatçı gelir: her gece " +
                     $"dünkü kârının %{Faturalar.TahsilatciTaban * 100f:0}'sini keser, her gün %{Faturalar.TahsilatciArtis * 100f:0} artar " +
                     $"(en çok %{Faturalar.TahsilatciTavan * 100f:0}); kesinti faturaya sayılmaz. {Faturalar.HacizGunu} gün sonra haciz: kasa " +
                     "yetiyorsa %10 cezayla alınır, yetmiyorsa tefeciden borç ya da iflas.\n\n" +
                     "Faturaya ve banka taksitlerine ödenen her tam 50 € = 1 tecrübe puanı. İflas ya da şirket satışı döngüyü kapatır, " +
                     "puanlar kalıcı olur (kurulum ekranında rozetler ve marka geliştirmeleri). Her ödenen fatura bir kart seçtirir ve " +
                     "yeni özel sipariş türleri açar (işletme ve vergi faturaları kart seçtirmez).\n\n" +
                     $"Büyük hedefler tecrübe puanı verir; hepsi tamamlanınca ya da {BuyukHedefler.ZaferGunu}. gün gelince oyunu kazanırsın.");
            var s = f.Siradaki;
            y.KutularBasla();
            if (s != null)
            {
                int gun = f.KalanGun(s);
                Color? r = gun <= 0 ? U.Kotu : gun <= 2 ? U.Uyari : (Color?)null;
                string ne = gun < 0 ? $"{-gun} gün gecikti · haciz {Faturalar.HacizGunu + gun + 1} gün sonra" : gun == 0 ? "bugün son gün" : gun + " gün";
                y.Kutu(gun < 0 ? "Gecikmiş fatura" : "Sıradaki fatura", Ft(s.Kalan), $"{s.ad} · {ne}", r, s.aciklama, r);
            }
            else y.Kutu("Sıradaki fatura", "—", f.Ozgur ? $"işletme faturası {Mathf.Max(0, f.SonrakiIsletmeGunu - GameClock.I.CompanyDay)} gün sonra" : "yeni fatura gelecek");
            if (f.Ozgur)
                y.Kutu("Biriken işletme gideri", Ft(f.BirikenIsletme), $"fatura {Mathf.Max(0, f.SonrakiIsletmeGunu - GameClock.I.CompanyDay)} gün sonra", null,
                       "Kira, abonelikler, sigorta ve işletme kalemleri her gece gidere yazılır (kâr ve vergi aynı) ama kasadan haftalık faturayla çıkar.");
            y.Kutu("Bu döngüde ödenen", Ft(f.OdenenDongu), $"{f.OdenenSayi} fatura", null,
                   "Banka kredisi taksitleri dahil. İflas ya da satışta tecrübe puanına çevrilir (tam 50 €'lar).");
            y.Kutu("Bekleyen tecrübe", $"+{f.BekleyenTecrube}", $"kalıcı: {Tecrube.Veri.puan} · {Tecrube.Veri.dongu}. döngü", U.Iyi,
                   "İflas ya da satışta kalıcı olur. Cepte kalan para sayılmaz.");
            y.KutularBitir();
            if (f.Gecikmis != null)
                y.Kucuk($"Tahsilatçı: bu gece dünkü kârının %{f.TahsilatciBuGece * 100f:0}'ini alacak · " +
                        $"bu döngüde aldığı {Ft(f.TahsilatciKesilen)}. Faturayı ödeyince durur.");
            if (s != null)
            {
                y.SatirBasla();
                var ss = s;
                y.Dugme($"Öde ({Ft(s.Kalan)})", () => f.Ode(ss), e.FreeCash >= s.Kalan, "vurgu");
                y.Dugme("Faturayı aç", () => FaturaKagidiniAc(ss.no), true, "kucuk-dg");   // u88: kâğıt fatura
                if (e.FreeCash < s.Kalan && f.TefeciAcik(s.Kalan - Math.Max(0L, e.FreeCash)))
                {
                    long t = f.TefeciTeklif(s.Kalan - Math.Max(0L, e.FreeCash));
                    y.Dugme($"{Faturalar.Tefeci}'den {Ft(t)} borç al", () => AskConfirm("Tefeciden borç",
                        $"{Faturalar.Tefeci} {Ft(t)} verir; geri ödemen {Ft(f.TefeciGeriOdeme(t))}. Ödeyene kadar her gece dünkü kârının " +
                        "%5–10'unu payı olarak alır (borçtan düşmez); iki haftayı geçerse payı ikiye katlanır.",
                        "Al", () => f.TefecidenAl(t)), true, "kucuk-dg");
                }
                y.SatirBitir();
                if (OzelSiparisler.AcikTur > 0)
                    y.Kucuk($"Açık özel sipariş türleri: {string.Join(", ", OzelSiparisler.Adlar, 0, OzelSiparisler.AcikTur)}" +
                            (OzelSiparisler.BugunGelen > 0 ? $" · bugün {OzelSiparisler.BugunGelen} geldi, {OzelSiparisler.BugunGec} geç" : ""));
            }

            int acik = 0;
            foreach (var x in f.Liste) if (!x.kapandi) acik++;
            y.AcilirBaslik("Fatura listesi", $"{acik} açık · {f.OdenenSayi} ödendi", null, faturaListesi, () => faturaListesi = !faturaListesi);
            if (faturaListesi)
                for (int i = f.Liste.Count - 1; i >= 0; i--)
                {
                    var x = f.Liste[i];
                    string durum = x.kapandi ? "ödendi" : f.KalanGun(x) < 0 ? $"{-f.KalanGun(x)} gün gecikti" : $"{f.KalanGun(x)} gün";
                    y.Tablo(new[] { $"{x.no}. {x.ad}", Ft(x.tutar), durum }, false, null,
                            new Color?[] { x.buyuk || x.son ? U.Uyari : (Color?)null, null, x.kapandi ? U.Iyi : f.KalanGun(x) <= 1 ? U.Kotu : (Color?)null });
                }
            if (!f.Ozgur)
                y.Not($"Gelecek faturalar: {Ft(Faturalar.TutarFor(Mathf.Min(Faturalar.SonFatura, (s != null && s.no <= Faturalar.SonFatura ? s.no : f.BorcOdenen) + 1)))}, " +
                      $"{Ft(Faturalar.TutarFor(Mathf.Min(Faturalar.SonFatura, (s != null && s.no <= Faturalar.SonFatura ? s.no : f.BorcOdenen) + 2)))}...");

            // u126: büyük hedefler
            var hy = new System.Text.StringBuilder($"Her biri bir kez tecrübe puanı verir (döngü kapanınca kalıcı). Hepsi tamamlanınca ya da {BuyukHedefler.ZaferGunu}. gün " +
                                                   $"batmadan gelirse oyunu kazanırsın (bugün {GameClock.I.CompanyDay}. gün).");
            foreach (var h in BuyukHedefler.Liste) hy.Append($"\n• {h.ad}: {h.aciklama}");
            y.Bolum($"Büyük hedefler · {BuyukHedefler.TamamSayisi} / {BuyukHedefler.Liste.Count}" + (BuyukHedefler.Zafer ? " · kazandın" : ""), hy.ToString());
            foreach (var h in BuyukHedefler.Liste)
            {
                // değer kısa kalsın: uzun değer anahtar sütununu daraltıyor, ad harf harf alt alta diziliyordu
                bool tm = BuyukHedefler.Tamam(h.id);
                y.KV((tm ? "✓ " : "") + h.ad, tm ? $"tamam · {BuyukHedefler.TarihOf(h.id)} · +{h.puan}"
                                                 : $"{(h.ilerleme != null ? h.ilerleme() : "")} · +{h.puan}", tm ? U.Iyi : (Color?)null);
            }

            // Kartlar
            if (f.Kartlar.Count > 0)
            {
                y.Bolum("Kartlar", "Fatura ödeyince seçtiğin kartlar. Kalıcı kartlar döngü bitene kadar sürer.");
                foreach (var k in f.Kartlar)
                    y.KV(f.KartAdi(k), f.KartAciklama(k) + (k.bitis > 0 ? $" · {Mathf.Max(0, k.bitis - GameClock.I.CompanyDay + 1)} gün kaldı" : ""));
            }
            if (Tecrube.Var(Rozet.DakikOdeyici) || Tecrube.Var(Rozet.ErkenKus))
                y.Kucuk($"Erken ödeme: bu döngüde {f.ErkenGun} gün erken ödedin" +
                        (Tecrube.Var(Rozet.DakikOdeyici) ? $" · kurye hızı +%{Mathf.Min(15, f.ErkenGun)}" : "") +
                        (Tecrube.Var(Rozet.ErkenKus) ? $" · sipariş +%{Mathf.Min(20, (f.ErkenGun / 4) * 2)}" : ""));

            // Tefeci
            y.Bolum($"Tefeci {Faturalar.Tefeci}", "Hızlı ama pahalı para: %10 faiz (Tefecinin dostu rozetiyle %5), borç sürdükçe her gece dünkü kârın %5–10'u " +
                                                 "payı olarak gider (borçtan düşmez), 14 günü geçince pay ikiye katlanır. Borcu ödeyince 5 gün yeniden vermez.");
            if (f.TefeciBorc > 0)
            {
                y.KV("Borç", $"{Ft(f.TefeciBorc)} (aldığın {Ft(f.TefeciAnapara)}) · günlük pay %{f.TefeciPayi * 100f:0} · bugüne kadar {Ft(f.TefeciKesilen)}", U.Uyari);
                y.Dugme($"Borcu kapat ({Ft(f.TefeciBorc)})", () => f.TefeciyeOde(), e.FreeCash >= f.TefeciBorc, "kucuk-dg");
            }
            else if (!f.TefeciMusait) y.Kucuk($"{Faturalar.Tefeci} şimdilik borç vermiyor (birkaç gün sonra).");
            else
            {
                long t = f.TefeciSinir;
                y.Kucuk($"En çok {Ft(t)} verir (son 7 günün ortalama kârının 5 katı).");
                y.Dugme($"{Ft(t)} borç al (geri ödeme {Ft(f.TefeciGeriOdeme(t))})", () => AskConfirm("Tefeciden borç",
                    $"{Faturalar.Tefeci} {Ft(t)} verir; geri ödemen {Ft(f.TefeciGeriOdeme(t))}. Ödeyene kadar her gece dünkü kârının %5–10'u gider.",
                    "Al", () => f.TefecidenAl(t)), true, "kucuk-dg");
            }

            // Kumar
            y.Bolum("Çift ya da hiç", $"Günde bir kez: yazı gelirse bahsin iki katı, tura gelirse hiç. Kazanma şansı %{f.KumarSansi * 100f:0}.");
            if (f.KumarBugunOynandi) y.Kucuk("Bugün oynadın. Yarın yine.");
            else
            {
                long serbest = Math.Max(0L, e.FreeCash);
                float[] oran = { 0.10f, 0.25f, 0.50f };
                y.Secim(new[] { "%10", "%25", "%50" }, kumarSecim, i => kumarSecim = i);
                long bahis = (long)(serbest * oran[Mathf.Clamp(kumarSecim, 0, 2)]) / 4000 * 4000;
                y.Dugme($"Yazı tura at ({Ft(bahis)})", () => AskConfirm("Çift ya da hiç",
                    $"{Ft(bahis)} ortaya konacak. %{f.KumarSansi * 100f:0} ihtimalle iki katı geri gelir, yoksa gider.",
                    "At", () => f.CiftYaDaHic(bahis)), bahis > 0, "kucuk-dg");
            }
            if (f.KumarKazanc + f.KumarKayip > 0)
                y.Kucuk($"Bu döngüde {f.KumarKazanc} kazandın, {f.KumarKayip} kaybettin · net {(f.KumarNet >= 0 ? "+" : "−")}{Ft(Math.Abs(f.KumarNet))}");

            // İflas (u82: ilk zorunlu iflastan sonra açılır)
            if (!Tecrube.Veri.elleIflas) { y.KartBitir(); return; }
            y.Bolum("İflas", "Döngüyü kendin kapatabilirsin: bu döngüde faturalara ödediğin para tecrübe puanı olur, şirket ve kayıt silinir, " +
                             "kurulum ekranında puanları harcayıp yeni bir şirketle daha güçlü başlarsın. Faturalar artık yetişmiyorsa erken iflas iyi bir hamledir.");
            y.Dugme($"İflas et (+{f.BekleyenTecrube} tecrübe puanı)", () => AskConfirm("İflas et",
                $"{CompanyProfile.Name} kapanacak, kayıt silinecek. Bu döngüde faturalara {Ft(f.OdenenDongu)} ödedin: +{f.BekleyenTecrube} tecrübe puanı " +
                $"kalıcı olur (toplam {Tecrube.Veri.puan + f.BekleyenTecrube}).",
                "Evet, iflas et", () => f.IflasEt(false)), true, "kucuk-dg");
            y.KartBitir();
        }
    }
}
