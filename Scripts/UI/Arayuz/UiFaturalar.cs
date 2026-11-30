using System;
using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>
    /// Fatura döngüsünün arayüzü (u80): Finans > Özet'te faturalar kartı (sıradaki fatura, ödeme, liste, tecrübe, aktif kartlar,
    /// tefeci, çift ya da hiç, iflas) ve kurulum ekranında tecrübe (rozetler, marka geliştirmeleri). Yazıcı ile.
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
            y.Baslik(f.Ozgur ? "Faturalar · özgürsün" : "Faturalar");
            y.Yardim($"Her {Faturalar.Aralik} günde bir fatura gelir ve büyür: başta hızla, sonra daha yavaş (6.'sı büyük fatura). Son günü geçerse tahsilatçı gelir: her gece " +
                     $"dünkü kârının %{Faturalar.TahsilatciTaban * 100f:0}'sini keser, her gün %{Faturalar.TahsilatciArtis * 100f:0} artar " +
                     $"(en çok %{Faturalar.TahsilatciTavan * 100f:0}); kesinti faturaya sayılmaz. {Faturalar.HacizGunu} gün sonra haciz: kasa " +
                     "yetiyorsa %10 cezayla alınır, yetmiyorsa tefeciden borç ya da iflas.\n\n" +
                     "Faturaya ve banka taksitlerine ödenen her tam 50 € = 1 tecrübe puanı. İflas ya da şirket satışı döngüyü kapatır, " +
                     "puanlar kalıcı olur (kurulum ekranında rozetler ve marka geliştirmeleri). Her ödenen fatura bir kart seçtirir ve " +
                     $"yeni özel sipariş türleri açar. {Faturalar.SonFatura}. fatura vergi dairesinindir: ödenince özgürlük.");
            var s = f.Siradaki;
            y.KutularBasla();
            if (s != null)
            {
                int gun = f.KalanGun(s);
                Color? r = gun <= 0 ? U.Kotu : gun <= 2 ? U.Uyari : (Color?)null;
                string ne = gun < 0 ? $"{-gun} gün gecikti · haciz {Faturalar.HacizGunu + gun + 1} gün sonra" : gun == 0 ? "bugün son gün" : gun + " gün";
                y.Kutu(gun < 0 ? "Gecikmiş fatura" : "Sıradaki fatura", Ft(s.Kalan), $"{s.ad} · {ne}", r, s.aciklama, r);
            }
            else y.Kutu("Sıradaki fatura", f.Ozgur ? "yok" : "—", f.Ozgur ? "bütün faturalar ödendi" : "yeni fatura gelecek");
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
                y.Not($"Gelecek faturalar: {Ft(Faturalar.TutarFor(Mathf.Min(Faturalar.SonFatura, (s != null ? s.no : f.OdenenSayi) + 1)))}, " +
                      $"{Ft(Faturalar.TutarFor(Mathf.Min(Faturalar.SonFatura, (s != null ? s.no : f.OdenenSayi) + 2)))}...");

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

        /// <summary>Kurulum ekranı: tecrübe puanı, rozetler ve marka geliştirmeleri (tecrübe puanıyla).</summary>
        void TecrubeBolumu(Yazici y)
        {
            var v = Tecrube.Veri;
            var m = Marka.Veri;
            y.KartBasla();
            y.Baslik($"Tecrübe · {v.puan} harcanabilir puan");
            y.Kucuk($"{v.dongu}. döngü · bugüne kadar faturalara {Ft(v.toplamOdenen)} ödedin" +
                    (v.enIleriFatura > 0 ? $" · en iyi döngüde {v.enIleriFatura} fatura" : "") +
                    (v.ozgurluk ? " · özgürlüğe ulaştın" : "") + ". Faturaya ödenen her 50 € = 1 puan; iflas ya da satışla kalıcı olur.");
            if (m.satilan > 0)
                y.Kucuk($"{m.satilan} şirket sattın: yeni Klasik oyun {Marka.Sehirler[Marka.SiradakiSehir]} şehrinde kurulur; " +
                        $"komisyon geliri kalıcı ×{Marka.GelirCarpani:0.00}.");
            y.Bolum("Rozetler", "Tek seferlik, kalıcı. Klasik oyunda etkili.");
            foreach (Rozet r in Enum.GetValues(typeof(Rozet)))
            {
                int i = (int)r;
                if (v.rozet[i]) { y.KV($"✓ {Tecrube.RozetAdlari[i]}", Tecrube.RozetEtkisi[i], U.Iyi); continue; }
                y.KV(Tecrube.RozetAdlari[i], Tecrube.RozetEtkisi[i]);
                var rr = r;
                y.Dugme($"Al — {Tecrube.RozetBedeli[i]} puan", () => Tecrube.RozetAl(rr), v.puan >= Tecrube.RozetBedeli[i], "kucuk-dg");
            }
            y.Bolum("Marka geliştirmeleri", "Seviyeli, kalıcı; bedeli her seviyede ikiye katlanır.");
            foreach (MarkaPerk p in Enum.GetValues(typeof(MarkaPerk)))
            {
                int lv = m.seviye[(int)p], maks = Marka.PerkMaks[(int)p];
                y.KV($"{Marka.PerkAdlari[(int)p]} ({lv}/{maks})", Marka.PerkEtkisi(p, lv));
                if (lv < maks)
                {
                    long bedel = Tecrube.PerkBedeli(p);
                    var perk = p;
                    y.Dugme($"Yükselt: {Marka.PerkEtkisi(p, lv + 1)} — {bedel} puan", () => Tecrube.PerkAl(perk), v.puan >= bedel, "kucuk-dg");
                }
            }
            y.KartBitir();
        }
    }
}
