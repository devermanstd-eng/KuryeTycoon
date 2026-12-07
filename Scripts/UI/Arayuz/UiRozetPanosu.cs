using System;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Rozet panosu (u88; u89'da oyunun kendi diliyle yeniden çizildi): kurulum ekranında tam ekran açılan pano. Tecrübe puanıyla
    /// alınan rozetler ve marka geliştirmeleri kurye yeleğine takılan iğne rozetler gibi karo karo dizilir: yuvarlak rozet, adı,
    /// (seviyeliyse) seviye çizgileri ve bedel. Alınmışlar şirket renginde, puanı yetmeyenler soluk. Üstüne gelince karonun
    /// üstünde bilgi kartı (ad, etki, bedel), tıklayınca alınır. Sağda "Nasıl çalışır?" kartı ve sayılar, altta "Puanları geri al"
    /// (iki tıkla) ve "Şirketi kurmaya geç". İflastan sonra kurulum ekranı panoyu kendiliğinden açar (Tecrube.PanoyuAc).
    /// Kurulum belgesinde (UiKurulum.cs) durur; görünüm Kurye.uss'te ("pano-" sınıfları).
    /// </summary>
    public partial class GameUI
    {
        bool panoAcik, panoSifirlaOnay;
        VisualElement panoPerde, panoIpucu, kurTecrube;
        Label panoIpucuAd, panoIpucuEtki, panoIpucuBedel, kurTecrubePuan, kurTecrubeOzet, kurTecrubeMarka;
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

        /// <summary>
        /// Kurulum ekranının sol sütunundaki tecrübe kutusu (u90): harcanabilir puan, kısa özet ve panoyu açan düğme.
        /// Bir kez kurulur (KurulumKokKur), değerleri TecrubeKutusuYenile günceller; puan da satış da yoksa gizlenir.
        /// </summary>
        void TecrubeKutusuKur(VisualElement ust)
        {
            kurTecrube = U.El(ust, "kurulum-kutu");
            var bas = U.Gecirgen(kurTecrube, "kurulum-tecrube-bas");
            U.Simge(bas, Icons.Kind.Star, Color.white, 22f);
            U.Kalin(bas, Dil.L("TECRÜBE"), "masa-etiket", "kurulum-tecrube-etiket");
            kurTecrubePuan = U.Kalin(bas, "", "kurulum-tecrube-puan");
            U.Yazi(bas, Dil.L("harcanabilir puan"), "kurulum-tecrube-birim");
            kurTecrubeOzet = U.Yazi(kurTecrube, "", "kurulum-not");
            kurTecrubeMarka = U.Yazi(kurTecrube, "", "kurulum-not");
            KurVurguDugme(kurTecrube, Dil.L("Rozet panosunu aç"), null, () => { panoAcik = true; panoSifirlaOnay = false; }, false,
                          "kurulum-dg", "kurulum-tam");
        }

        /// <summary>KurulumYaz'dan her kare.</summary>
        void TecrubeKutusuYenile()
        {
            if (kurTecrube == null) return;
            var v = Tecrube.Veri;
            bool goster = v.puan > 0 || v.toplamPuan > 0 || Marka.Veri.satilan > 0;
            U.Goster(kurTecrube, goster);
            if (!goster) return;
            U.Metin(kurTecrubePuan, v.puan.ToString());
            U.Metin(kurTecrubeOzet, Dil.F("{0}. döngü · bugüne kadar faturalara {1} ödedin", v.dongu, Ft(v.toplamOdenen)) +
                                    (v.enIleriFatura > 0 ? Dil.F(" · en iyi döngüde {0} fatura", v.enIleriFatura) : "") +
                                    (v.ozgurluk ? Dil.L(" · özgürlüğe ulaştın") : "") + Dil.L(". Faturaya ödenen her 50 € = 1 puan."));
            bool marka = Marka.Veri.satilan > 0;
            U.Goster(kurTecrubeMarka, marka);
            if (marka)
                U.Metin(kurTecrubeMarka, Dil.F("{0} şirket sattın: yeni Klasik oyun {1} şehrinde kurulur; ", Marka.Veri.satilan, Marka.Sehirler[Marka.SiradakiSehir]) +
                                         Dil.F("komisyon geliri kalıcı ×{0:0.00}.", Marka.GelirCarpani));
        }

        /// <summary>KurulumGuncelle'den her kare.</summary>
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
            sb.Append('|').Append(ColorUtility.ToHtmlStringRGB(UITheme.Accent));   // şirket rengi kurulumda değişebilir
            return sb.ToString();
        }

        void PanoKur()
        {
            panoPerde.Clear();
            var v = Tecrube.Veri;
            var m = Marka.Veri;

            // Üst: başlık ve harcanabilir puan
            var ust = U.Gecirgen(panoPerde, "pano-ust");
            // u90: geri düğmesi (Esc de kapatır: GameUI.OnGUI)
            var geri = U.Dugme(ust, Dil.L("← Geri"), () => { panoAcik = false; panoSifirlaOnay = false; }, "pano-geri");
            geri.tooltip = Dil.L("Geri dön (Esc)");
            var basliklar = U.Gecirgen(ust, "kolon");
            U.Kalin(basliklar, Dil.F("Rozet panosu · {0}. yuva", Tecrube.Yuva + 1), "pano-baslik");   // u98: her yuvanın kendi tecrübesi
            U.Yazi(basliklar, Dil.L("Tecrübe puanınla al; rozetler ve geliştirmeler her yeni şirkette seninle kalır."), "pano-baslik-alt");
            // u133: iflastan gelindiyse batma nedeni ve bir öneri (IflasAkisi)
            var iflas = IflasAkisi.Son;
            if (iflas != null)
            {
                var (oneriAd, oneriNeden) = IflasAkisi.Oneri();
                string satir = Dil.F("Seni batıran: {0}.", iflas.neden) + (oneriAd.Length > 0 ? Dil.F(" Önerilen: {0} ({1}).", oneriAd, oneriNeden) : "");
                U.Renk(U.Kalin(basliklar, satir, "pano-baslik-alt"), U.Hardal);
            }
            var hap = U.Gecirgen(ust, "masa-hap", "pano-hap");
            U.Simge(hap, Icons.Kind.Star, Color.white, 22f);
            U.Kalin(hap, v.puan.ToString(), "masa-hap-yazi");
            U.Yazi(hap, Dil.L("harcanabilir puan"), "masa-hap-alt");

            var orta = U.Gecirgen(panoPerde, "pano-orta");
            var pano = U.El(orta, "modal-kart", "pano");
            var kay = new ScrollView(ScrollViewMode.Vertical);
            kay.AddToClassList("kaydir");
            kay.AddToClassList("pano-kaydir");
            kay.horizontalScrollerVisibility = ScrollerVisibility.Hidden;
            pano.Add(kay);

            int rozetSayi = 0, rozetAlinan = 0;
            foreach (Rozet r in Enum.GetValues(typeof(Rozet)))
            {
                int i = (int)r;
                if (i >= Tecrube.RozetAdlari.Length) continue;
                rozetSayi++;
                if (v.rozet[i]) rozetAlinan++;
            }
            PanoBolum(kay, Dil.L("Rozetler"), $"{rozetAlinan} / {rozetSayi}", Dil.L("Tek seferlik, kalıcı. Klasik oyunda etkili."));
            var izgara = U.Gecirgen(kay, "pano-izgara");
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

            PanoBolum(kay, Dil.L("Marka geliştirmeleri"), null, Dil.L("Seviyeli, kalıcı; bedeli her seviyede ikiye katlanır."));
            var izgara2 = U.Gecirgen(kay, "pano-izgara");
            foreach (MarkaPerk p in Enum.GetValues(typeof(MarkaPerk)))
            {
                int pi = (int)p;
                int lv = m.seviye[pi], maks = Marka.PerkMaks[pi];
                bool dolu = lv >= maks;
                long bedel = dolu ? 0 : Tecrube.PerkBedeli(p);
                var pp = p;
                string etki = dolu ? Marka.PerkEtkisi(p, lv) : (lv > 0 ? Dil.F("Şimdi: {0}\nSonraki: ", Marka.PerkEtkisi(p, lv)) : "") + Marka.PerkEtkisi(p, lv + 1);
                PanoKaro(izgara2, PerkSimgeleri[pi % PerkSimgeleri.Length], Marka.PerkAdlari[pi], etki,
                         bedel, dolu, !dolu && v.puan >= bedel, lv, maks, () => Tecrube.PerkAl(pp));
            }

            // Sağ: nasıl çalışır ve sayılar
            var bilgi = U.Gecirgen(orta, "modal-kart", "pano-bilgi");
            U.Kalin(bilgi, Dil.L("Nasıl çalışır?"), "pano-bilgi-baslik");
            U.Yazi(bilgi, Dil.L("Faturaları öde, tecrübe puanı kazan: faturaya ödediğin her 50 € için 1 puan. Puanlar ömür boyu senin; ") +
                          Dil.L("iflas ya da şirket satışıyla döngü bitince kalıcı olur. Burada rozetlere ve marka geliştirmelerine harca: ") +
                          Dil.L("her yeni şirket daha güçlü başlar."), "pano-bilgi-yazi");
            U.Gecirgen(bilgi, "masa-ayrac");
            PanoSatir(bilgi, Dil.L("Döngü"), $"{v.dongu}.");
            PanoSatir(bilgi, Dil.L("İflas"), v.iflas.ToString());
            PanoSatir(bilgi, Dil.L("Toplam kazanılan"), Dil.F("{0} puan", v.toplamPuan));
            PanoSatir(bilgi, Dil.L("Harcanan"), Dil.F("{0} puan", Tecrube.Harcanan));
            PanoSatir(bilgi, Dil.L("Faturalara ödenen"), Ft(v.toplamOdenen));
            if (v.enIleriFatura > 0) PanoSatir(bilgi, Dil.L("En iyi döngü"), Dil.F("{0} fatura", v.enIleriFatura));

            // Alt: solda geri al (iki tıkla), sağda kuruluma geç
            var alt = U.Gecirgen(panoPerde, "pano-alt");
            long harcanan = Tecrube.Harcanan;
            var sifirla = MasaDugme(alt, panoSifirlaOnay ? Dil.L("Emin misin?") : Dil.L("Puanları geri al"),
                                    panoSifirlaOnay ? Dil.F("+{0} puan geri gelir", harcanan) : Dil.L("rozetler ve geliştirmeler sıfırlanır"),
                                    () =>
                                    {
                                        if (!MasaTikSerbest()) return;
                                        if (!panoSifirlaOnay) { panoSifirlaOnay = true; return; }
                                        panoSifirlaOnay = false;
                                        Tecrube.Sifirla();
                                    }, "ilk", panoSifirlaOnay ? "tehlike" : null);
            sifirla.SetEnabled(harcanan > 0);
            U.Gecirgen(alt, "esnek");
            if (IflasAkisi.Son != null)
            {
                // u133: iflas akışının 4. adımı. Aynı ad, renk ve ayarlarla tek tıkla yeni şirket; ya da kurulum ekranında değiştir.
                MasaDugme(alt, Dil.L("Adı ve rengi değiştir"), Dil.L("kurulum ekranı"), () => { panoAcik = false; panoSifirlaOnay = false; newGameSlot = Tecrube.Yuva; anaEkran = AnaEkran.Kurulum; });
                MasaDugme(alt, Dil.L("Hemen başla"), Dil.F("{0} · {1}. döngü", companyName, v.dongu), () =>
                {
                    if (!MasaTikSerbest()) return;
                    panoAcik = false; panoSifirlaOnay = false; newGameSlot = Tecrube.Yuva;
                    KurulumBasla();
                }, "vurgu");
            }
            else
                MasaDugme(alt, Dil.L("Şirketi kurmaya geç"), Dil.F("{0}. döngü", v.dongu), () => { panoAcik = false; panoSifirlaOnay = false; newGameSlot = Tecrube.Yuva; anaEkran = AnaEkran.Kurulum; }, "vurgu");   // u98: yeni şirket bu tecrübenin yuvasına

            // Bilgi kartı (üstüne gelince)
            panoIpucu = U.Gecirgen(panoPerde, "pano-ipucu");
            panoIpucuAd = U.Kalin(panoIpucu, "", "pano-ipucu-ad");
            panoIpucuEtki = U.Yazi(panoIpucu, "", "pano-ipucu-etki");
            panoIpucuBedel = U.Kalin(panoIpucu, "", "pano-ipucu-bedel");
            U.Goster(panoIpucu, false);
        }

        /// <summary>Bölüm başlığı: ad, isteğe bağlı sayaç çipi ("3 / 9"), altında kısa açıklama.</summary>
        static void PanoBolum(VisualElement ust, string ad, string sayac, string aciklama)
        {
            var s = U.Gecirgen(ust, "pano-bolum");
            U.Kalin(s, ad, "pano-bolum-ad");
            if (!string.IsNullOrEmpty(sayac)) U.Cip(s, sayac, U.Soluk);
            U.Yazi(ust, aciklama, "pano-bolum-alt");
        }

        static void PanoSatir(VisualElement ust, string ad, string deger)
        {
            var s = U.Gecirgen(ust, "pano-satir");
            U.Yazi(s, ad, "pano-satir-ad");
            U.Kalin(s, deger, "pano-satir-deger");
        }

        /// <summary>
        /// Bir karo: yuvarlak iğne rozet (simge), adı, seviyeliyse seviye çizgileri, altında bedel ya da "Alındı".
        /// Üstüne gelince bilgi kartı, tıklayınca al.
        /// </summary>
        void PanoKaro(VisualElement ust, Icons.Kind simge, string ad, string etki, long bedel, bool alindi, bool alinir,
                      int seviye, int maks, Func<bool> al)
        {
            var karo = U.El(ust, "pano-karo");
            if (alindi) karo.AddToClassList("alindi");
            else if (!alinir) karo.AddToClassList("pahali");
            var pin = U.Gecirgen(karo, "pano-pin");
            if (alindi || seviye > 0)
            {
                // sahip olunan rozet şirket renginde
                U.Zemin(pin, U.A(UITheme.Accent, 0.28f));
                MasaKenar(pin, MasaVurgu);
            }
            U.Simge(pin, simge, Color.white, 40f);
            U.Kalin(karo, ad, "pano-karo-ad");
            if (seviye >= 0 && maks > 0) U.Seviyeler(karo, seviye, maks, MasaVurgu).AddToClassList("pano-seviye");
            var by = U.Gecirgen(karo, "pano-bedel");
            if (alindi) U.Kalin(by, seviye < 0 ? Dil.L("✓ Alındı") : Dil.L("✓ En üst seviye"), "pano-bedel-yazi", "iyi");
            else
            {
                U.Simge(by, Icons.Kind.Star, Color.white, 14f);
                U.Kalin(by, bedel.ToString(), "pano-bedel-yazi", alinir ? null : "yetmez");
            }

            karo.RegisterCallback<PointerEnterEvent>(_ =>
            {
                if (panoIpucu == null) return;
                U.Metin(panoIpucuAd, ad);
                U.Metin(panoIpucuEtki, Buyut(etki));
                if (alindi) { U.Metin(panoIpucuBedel, seviye < 0 ? Dil.L("Alındı") : Dil.L("En üst seviye")); U.Renk(panoIpucuBedel, U.Iyi); }
                else
                {
                    U.Metin(panoIpucuBedel, alinir ? Dil.F("{0} puan · tıkla, al", bedel) : Dil.F("{0} puan · puanın yetmiyor", bedel));
                    U.Renk(panoIpucuBedel, alinir ? U.Hardal : U.Kotu);
                }
                var r = karo.worldBound;
                var p = panoPerde.WorldToLocal(new Vector2(r.center.x, r.yMin));
                panoIpucu.style.left = p.x;
                panoIpucu.style.top = p.y - 8f;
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
