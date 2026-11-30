using System;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Rozet panosu (u88, Bills Must Be Paid'deki yüzük kutusunun karşılığı): kurulum ekranında tam ekran açılan pano. Tecrübe puanıyla
    /// alınan rozetler ve marka geliştirmeleri karo karo dizilir: alınmışlar altın çerçeveli, puanı yetmeyenler soluk. Üstüne gelince
    /// karonun üstünde bilgi kartı (ad, etki, bedel), tıklayınca alınır. Sağda "Bilgi" kutusu, altta "Puanları geri al" (iki tıkla) ve
    /// "Şirketi kurmaya geç". İflastan sonra kurulum ekranı panoyu kendiliğinden açar (Tecrube.PanoyuAc).
    /// Kurulum belgesinde (UiKurulum.cs) durur; görünüm Kurye.uss'te ("pano-" sınıfları).
    /// </summary>
    public partial class GameUI
    {
        bool panoAcik, panoSifirlaOnay;
        VisualElement panoPerde, panoIpucu;
        Label panoIpucuAd, panoIpucuEtki, panoIpucuBedel;
        string panoImza = "";

        static readonly Icons.Kind[] RozetSimgeleri =
        {
            Icons.Kind.Clock, Icons.Kind.Sun, Icons.Kind.Flag, Icons.Kind.Phone, Icons.Kind.Coins,
            Icons.Kind.Heart, Icons.Kind.Star, Icons.Kind.Wallet, Icons.Kind.Chart
        };
        static readonly Icons.Kind[] PerkSimgeleri =
        {
            Icons.Kind.Wallet, Icons.Kind.Campaigns, Icons.Kind.Couriers, Icons.Kind.Finance, Icons.Kind.Hiring, Icons.Kind.Settings
        };

        /// <summary>Kurulum ekranındaki kısa tecrübe kartı: özet ve panoyu açan düğme.</summary>
        void TecrubeKarti(Yazici y)
        {
            var v = Tecrube.Veri;
            y.KartBasla();
            y.Baslik($"Tecrübe · {v.puan} harcanabilir puan");
            y.Kucuk($"{v.dongu}. döngü · bugüne kadar faturalara {Ft(v.toplamOdenen)} ödedin" +
                    (v.enIleriFatura > 0 ? $" · en iyi döngüde {v.enIleriFatura} fatura" : "") +
                    (v.ozgurluk ? " · özgürlüğe ulaştın" : "") + ". Faturaya ödenen her 50 € = 1 puan.");
            if (Marka.Veri.satilan > 0)
                y.Kucuk($"{Marka.Veri.satilan} şirket sattın: yeni Klasik oyun {Marka.Sehirler[Marka.SiradakiSehir]} şehrinde kurulur; " +
                        $"komisyon geliri kalıcı ×{Marka.GelirCarpani:0.00}.");
            y.SatirBasla();
            y.Dugme("Rozet panosunu aç", () => { panoAcik = true; panoSifirlaOnay = false; }, true, "vurgu");
            y.SatirBitir();
            y.KartBitir();
        }

        /// <summary>KurulumYaz'dan her kare.</summary>
        void PanoYenile()
        {
            if (kurulumDoc == null || kurulumKok == null) return;
            var root = kurulumDoc.rootVisualElement;
            if (root == null) return;
            if (Tecrube.PanoyuAc)
            {
                Tecrube.PanoyuAc = false;
                if (Tecrube.Veri.puan > 0 && Senaryo.Secili == Senaryo.Tur.Klasik) panoAcik = true;
            }
            if (panoPerde == null || panoPerde.parent == null)
            {
                panoPerde = U.El(root, "pano-perde");
                panoImza = "";
            }
            U.Goster(panoPerde, panoAcik);
            if (!panoAcik) return;

            string imza = PanoImzasi();
            if (imza == panoImza) return;
            panoImza = imza;
            try { PanoKur(); }
            catch (Exception ex)
            {
                Debug.LogError($"Rozet panosu kurulamadı: {ex.GetType().Name}: {ex.Message}\n{ex.StackTrace}");
                panoAcik = false;
                panoPerde.Clear();
            }
        }

        string PanoImzasi()
        {
            var v = Tecrube.Veri;
            var sb = new System.Text.StringBuilder();
            sb.Append(v.puan).Append('|').Append(panoSifirlaOnay);
            foreach (var r in v.rozet) sb.Append(r ? '1' : '0');
            foreach (var s in Marka.Veri.seviye) sb.Append(s);
            return sb.ToString();
        }

        void PanoKur()
        {
            panoPerde.Clear();
            var v = Tecrube.Veri;
            var m = Marka.Veri;

            var ust = U.Gecirgen(panoPerde, "pano-ust");
            U.Kalin(ust, "Rozet panosu", "pano-baslik");
            var hap = U.El(ust, "masa-hap", "pano-hap");
            U.Simge(hap, Icons.Kind.Star, Color.white, 24f);
            U.Kalin(hap, v.puan.ToString(), "masa-hap-yazi");

            var orta = U.Gecirgen(panoPerde, "pano-orta");
            var pano = U.El(orta, "pano");
            U.Kalin(pano, "ROZETLER", "pano-bolum");
            U.Yazi(pano, "Tek seferlik, kalıcı. Klasik oyunda etkili.", "pano-bolum-alt");
            var izgara = U.Gecirgen(pano, "pano-izgara");
            foreach (Rozet r in Enum.GetValues(typeof(Rozet)))
            {
                int i = (int)r;
                if (i >= Tecrube.RozetAdlari.Length) continue;
                bool alindi = v.rozet[i];
                long bedel = Tecrube.RozetBedeli[i];
                var rr = r;
                PanoKaro(izgara, RozetSimgeleri[i % RozetSimgeleri.Length], Tecrube.RozetAdlari[i], Tecrube.RozetEtkisi[i],
                         bedel, alindi, v.puan >= bedel, -1, 0, () => Tecrube.RozetAl(rr));
            }

            U.Kalin(pano, "MARKA GELİŞTİRMELERİ", "pano-bolum");
            U.Yazi(pano, "Seviyeli, kalıcı; bedeli her seviyede ikiye katlanır.", "pano-bolum-alt");
            var izgara2 = U.Gecirgen(pano, "pano-izgara");
            foreach (MarkaPerk p in Enum.GetValues(typeof(MarkaPerk)))
            {
                int pi = (int)p;
                int lv = m.seviye[pi], maks = Marka.PerkMaks[pi];
                bool dolu = lv >= maks;
                long bedel = dolu ? 0 : Tecrube.PerkBedeli(p);
                var pp = p;
                string etki = dolu ? Marka.PerkEtkisi(p, lv) : (lv > 0 ? $"Şimdi: {Marka.PerkEtkisi(p, lv)}\nSonraki: " : "") + Marka.PerkEtkisi(p, lv + 1);
                PanoKaro(izgara2, PerkSimgeleri[pi % PerkSimgeleri.Length], Marka.PerkAdlari[pi], etki,
                         bedel, dolu, !dolu && v.puan >= bedel, lv, maks, () => Tecrube.PerkAl(pp));
            }

            // Sağ: bilgi
            var bilgi = U.El(orta, "masa-bilgi", "pano-bilgi");
            var bb = U.Gecirgen(bilgi, "masa-bilgi-ust");
            U.Simge(bb, Icons.Kind.Star, Color.white, 26f);
            U.Kalin(bb, "Bilgi", "masa-bilgi-baslik");
            U.Yazi(bilgi, "Faturaları öde, tecrübe puanı kazan: faturaya ödediğin her 50 € için 1 puan. Puanlar ömür boyu senin; " +
                          "iflas ya da şirket satışıyla döngü bitince kalıcı olur. Burada rozetlere ve marka geliştirmelerine harca: " +
                          "her yeni şirket daha güçlü başlar.", "masa-bilgi-yazi");
            U.Yazi(bilgi, $"{v.dongu}. döngü · {v.iflas} iflas\nToplam kazanılan: {v.toplamPuan} puan\nHarcanan: {Tecrube.Harcanan} puan\n" +
                          $"Faturalara ödenen: {Ft(v.toplamOdenen)}" + (v.enIleriFatura > 0 ? $"\nEn iyi döngü: {v.enIleriFatura} fatura" : ""),
                   "masa-bilgi-yazi", "pano-istatistik");

            // Alt
            var alt = U.Gecirgen(panoPerde, "pano-alt");
            long harcanan = Tecrube.Harcanan;
            var sifirla = MasaDugme(alt, panoSifirlaOnay ? "Emin misin?" : "Puanları geri al",
                                    panoSifirlaOnay ? $"+{harcanan} puan geri gelir" : "rozetler ve geliştirmeler sıfırlanır",
                                    () =>
                                    {
                                        if (!MasaTikSerbest()) return;
                                        if (!panoSifirlaOnay) { panoSifirlaOnay = true; return; }
                                        panoSifirlaOnay = false;
                                        Tecrube.Sifirla();
                                    });
            sifirla.SetEnabled(harcanan > 0);
            U.Gecirgen(alt, "esnek");
            MasaDugme(alt, "Şirketi kurmaya geç", $"{v.dongu}. döngü", () => { panoAcik = false; panoSifirlaOnay = false; }, "vurgu");

            // Bilgi kartı (üstüne gelince)
            panoIpucu = U.Gecirgen(panoPerde, "pano-ipucu");
            panoIpucuAd = U.Kalin(panoIpucu, "", "pano-ipucu-ad");
            panoIpucuEtki = U.Yazi(panoIpucu, "", "pano-ipucu-etki");
            panoIpucuBedel = U.Kalin(panoIpucu, "", "pano-ipucu-bedel");
            U.Goster(panoIpucu, false);
        }

        /// <summary>Bir karo: simge, altında bedel; seviyeliyse noktalar. Üstüne gelince bilgi kartı, tıklayınca al.</summary>
        void PanoKaro(VisualElement ust, Icons.Kind simge, string ad, string etki, long bedel, bool alindi, bool alinir,
                      int seviye, int maks, Func<bool> al)
        {
            var kap = U.Gecirgen(ust, "pano-karo-kap");
            var karo = U.El(kap, "pano-karo");
            if (alindi) karo.AddToClassList("alindi");
            else if (!alinir) karo.AddToClassList("pahali");
            U.Simge(karo, simge, Color.white, 54f, "pano-karo-simge");
            if (seviye >= 0 && maks > 0) U.Seviyeler(karo, seviye, maks, MasaAltin).AddToClassList("pano-seviye");
            var by = U.Gecirgen(kap, "pano-bedel");
            if (alindi && seviye < 0) U.Kalin(by, "✓ alındı", "pano-bedel-yazi", "iyi");
            else if (alindi) U.Kalin(by, "en üst seviye", "pano-bedel-yazi", "iyi");
            else
            {
                U.Simge(by, Icons.Kind.Star, Color.white, 14f);
                U.Kalin(by, bedel.ToString(), "pano-bedel-yazi");
            }

            karo.RegisterCallback<PointerEnterEvent>(_ =>
            {
                if (panoIpucu == null) return;
                U.Metin(panoIpucuAd, ad);
                U.Metin(panoIpucuEtki, Buyut(etki));
                if (alindi) { U.Metin(panoIpucuBedel, seviye < 0 ? "Alındı" : "En üst seviye"); U.Renk(panoIpucuBedel, U.Iyi); }
                else { U.Metin(panoIpucuBedel, $"{bedel} puan"); U.Renk(panoIpucuBedel, alinir ? MasaAltin : U.Kotu); }
                var r = karo.worldBound;
                var p = panoPerde.WorldToLocal(new Vector2(r.center.x, r.yMin));
                panoIpucu.style.left = p.x;
                panoIpucu.style.top = p.y - 10f;
                U.Goster(panoIpucu, true);
            });
            karo.RegisterCallback<PointerLeaveEvent>(_ => { if (panoIpucu != null) U.Goster(panoIpucu, false); });
            U.Tikla(karo, () =>
            {
                if (alindi || !MasaTikSerbest()) return;   // çift tık iki seviye almasın
                if (!alinir) { karo.AddToClassList("salla"); karo.schedule.Execute(() => karo.RemoveFromClassList("salla")).StartingIn(250); return; }
                panoSifirlaOnay = false;
                al();   // imza değişir, pano yeniden kurulur
            });
        }

        static string Buyut(string m) => string.IsNullOrEmpty(m) ? m : char.ToUpper(m[0], new System.Globalization.CultureInfo("tr-TR")) + m.Substring(1);
    }
}
