using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Krem görünümde "masa" ekranları: gün sonu, fatura kâğıdı, kart seçimi, iflas ve dönüşüm. Ne zaman açılıp kapandıkları, seçenekleri
    /// ve hesapları UiMasa.cs'te aynen; burada yalnız görünüm var. Hepsi olay kartının kalıbında: başlık, en çok üç büyük sayı, kısa metin,
    /// tek ana düğme; dökümler ve uzun metinler "?" ile açılır. Bir ekran kurulurken hata çıkarsa olay düz olay kartıyla gösterilir (UiMasa).
    /// Stil: Resources/UI/Arayuz/Krem/MasaKrem.uss, "ko-" sınıfları: OlayKartiKrem.uss.
    /// </summary>
    public partial class GameUI
    {
        bool kremMasaAcik;   // "?" açık mı (ekran değişince kapanır)

        /// <summary>ev null: elle açılan fatura.</summary>
        void MasaKremKur(GameEvent ev)
        {
            if (ev == null) { FaturaKremKur(null, SeciliFatura()); return; }
            switch (ev.gorunum)
            {
                case "gunsonu": GunSonuKremKur(ev); break;
                case "kartsec": KartSecKremKur(ev); break;
                case "fatura": FaturaKremKur(ev, ev.veri as Fatura); break;
                case "donusum": DonusumKremKur(ev); break;
                case "iflas": IflasKremKur(ev); break;
                default: throw new InvalidOperationException("bilinmeyen görünüm: " + ev.gorunum);   // dil:yok
            }
        }

        // ------------------------------------------------------------------ ortak parçalar

        /// <summary>Ortadaki kart: 3B simge, başlık ve soluk alt başlık; soru: sağda "?" (kremMasaAcik). Dönüş: içerik sütunu.</summary>
        VisualElement KremMasaKart(string simge, string baslik, string alt, bool soru, float en = 640f)
        {
            var kart = U.El(U.Gecirgen(masaPerde, "masa-sahne"), "modal-kart", "masa-kart", "km-kart");
            kart.style.width = en;
            kart.style.maxHeight = Mathf.Max(200f, UiEkranYuksekligi - 40f);
            var ust = K.Sira(kart, "ko-ust");
            V2Simge(ust, simge, "ko-3d");
            var g = K.Kolon(ust, "k-esnek");
            K.Yazi(g, baslik, "k-sar", "ko-baslik");
            if (!string.IsNullOrEmpty(alt)) K.Yazi(g, alt, "k-soluk", "k-sar", "km-alt-baslik");
            if (soru)
            {
                var s = U.Tikla(K.Yazi(ust, "?", "k-soru", "ko-soru"), () => { if (MasaTikSerbest()) kremMasaAcik = !kremMasaAcik; });
                U.Sinif(s, "acik", kremMasaAcik);
            }
            return K.Kolon(kart, "ko-ic");
        }

        static VisualElement KremMasaSayilar(VisualElement ic) => K.Sayilar(K.Kart(ic, "ko-sayilar"));

        static K.SayiP KremMasaSayi(VisualElement ust, string ad, string deger, string ton = null)
        {
            var s = K.BuyukSayi(ust, ad);
            s.Ayarla(deger, ton);
            return s;
        }

        /// <summary>"?" açıkken görünen, kendi içinde kayan döküm alanı.</summary>
        static VisualElement KremMasaDokum(VisualElement ic)
        {
            var k = K.Kaydir(K.Kart(ic, "km-dokum"));
            k.AddToClassList("ko-ayrinti");
            return k.contentContainer;
        }

        static void KremMasaMetin(VisualElement ust, string m)
        {
            if (string.IsNullOrEmpty(m)) return;
            K.Yazi(ust, m.Trim(), "k-sar", "km-dokum-yazi").enableRichText = true;
        }

        static void KremMasaEtiket(VisualElement ust, string simge, string yazi, string ton = null)
        {
            var e = K.Sira(ust, "ko-etiket", ton == "k-iyi" ? "iyi" : ton == "k-kotu" ? "kotu" : "notr");
            K.Simge(e, simge, 20f);
            K.Yazi(e, yazi, ton);
        }

        static string KalanGunYazisi(int g) => g < 0 ? Dil.F("{0} gün gecikti", -g) : g == 0 ? Dil.L("Bugün son gün") : Dil.F("{0} gün kaldı", g);

        // ------------------------------------------------------------------ gün sonu

        void GunSonuKremKur(GameEvent ev)
        {
            var v = ev.veri as GunSonuVerisi;
            if (v == null) throw new InvalidOperationException("gün sonu verisi yok");   // dil:yok
            var f = Faturalar.I;
            bool fat = f != null && Faturalar.Etkin;
            var ic = KremMasaKart("takvim", Dil.L("Gün sonu"), v.tarih, true, 680f);

            var s = KremMasaSayilar(ic);
            KremMasaSayi(s, Dil.L("Net kâr"), (v.net >= 0 ? "+" : "−") + Ft(Math.Abs(v.net)), v.net >= 0 ? "k-iyi" : "k-kotu");
            KremMasaSayi(s, Dil.L("Teslimat"), v.teslimat.ToString());
            KremMasaSayi(s, Dil.L("Kasa"), Ft(v.kasa), v.kasa < 0 ? "k-kotu" : null);

            var e = U.Gecirgen(ic, "ko-etiketler", "km-etiketler");
            KremMasaEtiket(e, v.iptal > 0 ? "uyari" : "tik", v.iptal > 0 ? Dil.F("{0} iptal", v.iptal) + $" · %{v.iptalOrani * 100f:0}" : Dil.L("iptal yok"),
                           v.iptalOrani > 0.05f ? "k-kotu" : v.iptal == 0 ? "k-iyi" : null);
            if (v.itibarVar)
            {
                float d = v.itibarDegisim;
                KremMasaEtiket(e, "itibar", v.itibar.ToString("0.0") + (Mathf.Abs(d) >= 0.005f ? (d > 0f ? "  +" : "  −") + Mathf.Abs(d).ToString("0.00") : ""),
                               d > 0.005f ? "k-iyi" : d < -0.005f ? "k-kotu" : null);
            }
            if (!string.IsNullOrEmpty(v.gununKuryesi)) KremMasaEtiket(e, "kupa", v.gununKuryesi + " · " + Dil.F("{0} paket", v.gununKuryesiPaket));

            // sıradaki fatura: kasanın yettiği kadar dolu; basınca fatura açılır
            var x = fat ? f.Siradaki : null;
            if (x != null)
            {
                int g = f.KalanGun(x);
                long serbest = Math.Max(0L, EconomyManager.I.FreeCash);
                var h = K.HedefCubugu(ic, "fis");
                h.kok.AddToClassList("km-fatura-serit");
                h.kok.AddToClassList("tiklanir");
                U.Tikla(h.kok, () => MasaSec(0, () => FaturaKagidiniAc(x.no)));
                float oran = x.Kalan > 0 ? Mathf.Clamp01(serbest / (float)x.Kalan) : 1f;
                h.Ayarla(x.ad, oran, Ft(x.Kalan) + " · " + KalanGunYazisi(g), oran >= 1f ? K.Yesil : g <= 1 ? K.Kirmizi : K.Sari);
                if (g < 0) K.Ton(h.deger, "k-kotu");
            }

            if (kremMasaAcik)
            {
                var d = KremMasaDokum(ic);
                K.KV(d, Dil.L("Gelir"), Ft(v.gelir));
                K.KV(d, "   " + Dil.L("komisyon"), Ft(v.komisyon));
                K.KV(d, "   " + Dil.L("teslimat ücreti"), Ft(v.ucret));
                if (v.digerGelir > 0) K.KV(d, "   " + Dil.L("diğer"), Ft(v.digerGelir));
                K.KV(d, Dil.L("Gider"), (v.gider > 0 ? "−" : "") + Ft(v.gider));
                if (v.kuryeHakedis > 0) KremMasaMetin(d, Dil.F("bunun {0}'ı kurye hakedişi", Ft(v.kuryeHakedis)));
                if (v.kasaDegisimVar) K.KV(d, Dil.L("Kasa"), Dil.L("dünden ") + (v.kasaDegisim >= 0 ? "+" : "−") + Ft(Math.Abs(v.kasaDegisim)), v.kasaDegisim >= 0 ? "k-iyi" : "k-kotu");
                K.KV(d, Dil.L("Harcanabilir"), Ft(v.serbest), v.serbest < 0 ? "k-kotu" : null);
                K.Cizgi(d);
                KremMasaMetin(d, ev.body);
                if (ev.choices.Count > 1)
                    K.Dugme(d, Dil.L("Gün sonu ekranını kapat (Ayarlar'dan açılır)"), () => MasaSec(1), "k-alt-ara", "km-kapat");
            }

            var alt = K.Sira(ic, "km-alt");
            K.Dugme(alt, Dil.L("Geliştirme"), () => MasaSec(0, () => SekmeyeGit(Tab.Gelistirmeler)), "km-yan");
            if (fat && !f.KumarBugunOynandi)
            {
                long bahis = Math.Max(0L, EconomyManager.I.FreeCash) / 4 / 4000 * 4000;
                if (bahis > 0)
                    K.Dugme(alt, Dil.L("Çift ya da hiç") + " · " + Ft(bahis), () => AskConfirm(Dil.L("Çift ya da hiç"),
                        Dil.F("Harcanabilir paranın dörtte biri, {0} ortaya konacak. %{1:0} ihtimalle iki katı geri gelir, yoksa gider. Günde bir kez.", Ft(bahis), f.KumarSansi * 100f),
                        Dil.L("At"), () => f.CiftYaDaHic(bahis)), "k-ara", "km-yan");
            }
            K.Dugme(alt, Dil.L("Devam"), () => MasaSec(0), "k-ana", "k-byk", "k-esnek", "k-ara");
        }

        // ------------------------------------------------------------------ kart seçimi

        static string KremKartSimgesi(int k)
        {
            switch ((Icons.Kind)k)
            {
                case Icons.Kind.Wallet: case Icons.Kind.Coins: return "para";
                case Icons.Kind.Finance: return "fis";
                case Icons.Kind.Phone: return "telefon";
                case Icons.Kind.Orders: return "canta";
                case Icons.Kind.Bolt: return "enerji";
                case Icons.Kind.Hiring: return "kart";
                case Icons.Kind.Heart: return "kalp";
                default: return "saat";
            }
        }

        void KartSecKremKur(GameEvent ev)
        {
            var kartlar = ev.veri as List<KartGorunumu>;
            if (kartlar == null || kartlar.Count != ev.choices.Count) throw new InvalidOperationException("kart görünümleri seçeneklerle uyuşmuyor");   // dil:yok
            var f = Faturalar.I;
            var ic = KremMasaKart("bil_kupa", Dil.L("Bir kart seç"), f != null ? Dil.F("{0}. fatura ödendi", f.OdenenSayi) : null, false,
                                  Mathf.Min(UiEkranGenisligi - 24f, 48f + kartlar.Count * 262f));
            var sira = K.Sira(ic, "km-kartlar");
            for (int i = 0; i < kartlar.Count; i++)
            {
                var k = kartlar[i];
                int idx = i;
                // kartın tamamı basılır; üstüne gelince düğmesi sararır
                var c = U.Tikla(K.Kart(sira, "km-secim", "tiklanir"), () => MasaSec(idx));
                if (i == kartlar.Count - 1) c.AddToClassList("son");
                K.Simge(c, KremKartSimgesi(k.simge), 52f);
                K.Yazi(c, k.ad, "k-orta", "k-sar", "km-ortali");
                K.Etiket(c, k.sure, k.tur == 0 ? "yesil" : k.tur == 1 ? "mavi" : "sari").AddToClassList("km-sure");
                K.Bosluk(c);
                if (!string.IsNullOrEmpty(k.once))
                {
                    K.Yazi(c, k.sonra, "k-iyi", "km-sonra");
                    K.Yazi(c, k.oncekiAd ?? "", "k-soluk", "k-tek", "km-ortali");
                    K.Yazi(c, Dil.L("şimdi") + " " + k.once, "k-soluk", "k-tek", "km-ortali");
                }
                else K.Yazi(c, k.aciklama, "k-soluk", "k-sar", "km-ortali");
                K.Bosluk(c);
                K.Dugme(c, Dil.L("Seç"), () => MasaSec(idx), "km-sec-dg");
            }
        }

        // ------------------------------------------------------------------ fatura kâğıdı

        void FaturaKremKur(GameEvent ev, Fatura x)
        {
            var f = Faturalar.I;
            if (x == null || f == null) throw new InvalidOperationException("fatura yok");   // dil:yok
            bool elle = ev == null;
            var eco = EconomyManager.I;
            int kalan = f.KalanGun(x);
            string durum = x.kapandi ? Dil.L("Ödendi") : kalan < 0 ? Dil.L("Gecikti") : x.son ? Dil.L("Son fatura") : x.buyuk ? Dil.L("Büyük fatura") : null;
            string kurum = Faturalar.Kurum(x), baslik = elle || string.IsNullOrEmpty(ev.title) ? x.ad : ev.title;
            var ic = KremMasaKart("fatura", baslik, (baslik == x.ad ? kurum : x.ad + " · " + kurum) + (durum != null ? " · " + durum : ""), true, 720f);

            var s = KremMasaSayilar(ic);
            KremMasaSayi(s, x.kapandi ? Dil.L("Ödendi") : Dil.L("Tutar"), Ft(x.kapandi ? x.tutar : x.Kalan), x.kapandi ? "k-iyi" : null);
            if (!x.kapandi)
            {
                KremMasaSayi(s, kalan < 0 ? Dil.L("Gecikti") : Dil.L("Son ödeme"), kalan == 0 ? Dil.L("Bugün") : Dil.F("{0} gün", Mathf.Abs(kalan)),
                             kalan < 0 ? "k-kotu" : kalan <= 1 ? "k-vur" : null);
                KremMasaSayi(s, Dil.L("Harcanabilir"), Ft(eco.FreeCash), eco.FreeCash >= x.Kalan ? "k-iyi" : "k-kotu");
            }
            if (!x.kapandi && x.odenen > 0)
            {
                var h = K.HedefCubugu(ic, "tik");
                h.kok.AddToClassList("km-fatura-serit");
                h.Ayarla(Dil.L("Ödendi"), x.tutar > 0 ? x.odenen / (float)x.tutar : 0f, Ft(x.odenen) + " / " + Ft(x.tutar), K.Yesil);
            }

            if (elle) FaturaKremYolu(ic, f, x);

            string metin = ((elle ? x.aciklama : ev.body) ?? "").Trim(), kisa = OlayKisa(metin, 118);
            if (kremMasaAcik)
            {
                var d = KremMasaDokum(ic);
                KremMasaMetin(d, metin);
                if (!elle && !string.IsNullOrEmpty(x.aciklama) && !metin.Contains(x.aciklama)) KremMasaMetin(d, x.aciklama);
                if (!x.kapandi)
                {
                    KremMasaMetin(d, Dil.L("Son gününü geçirme: tahsilatçı her gece kazancından keser, ardından haciz gelir."));
                    K.KV(d, Dil.L("Ödeyince"), Dil.L("1 kart seç"), "k-iyi");
                }
                K.KV(d, Dil.L("Tecrübe"), Dil.F("+{0} bu döngü", f.BekleyenTecrube));
                if (f.TahsilatciKesilen > 0)
                    KremMasaMetin(d, Dil.F("Tahsilatçı bu gece dünkü kârının %{0:0}'ini alacak · bu döngüde aldığı {1}", f.TahsilatciBuGece * 100f, Ft(f.TahsilatciKesilen)));
            }
            else if (kisa.Length > 0) K.Yazi(ic, kisa, "k-sar", "ko-metin");

            if (!elle) { KremSecenekler(ic, ev, idx => MasaSec(idx)); return; }

            // en çok iki uyarı: eksik para (varsa Vinnie), tahsilatçı
            long eksik = x.kapandi ? 0L : x.Kalan - Math.Max(0L, eco.FreeCash);
            var uyarilarKok = K.Kolon(ic, "km-uyarilar");
            if (eksik > 0)
            {
                bool tefeci = f.TefeciAcik(eksik);
                var u = K.UyariSeridi(uyarilarKok);
                if (tefeci)
                {
                    long t = f.TefeciTeklif(eksik);
                    u.Ayarla(Dil.F("{0} eksik", Ft(eksik)), Dil.F("{0}'yi ara", Faturalar.Tefeci), () => AskConfirm(Dil.L("Tefeciden borç"),
                        Dil.F("{0} {1} verir; geri ödemen {2}. Ödeyene kadar her gece dünkü kârının ", Faturalar.Tefeci, Ft(t), Ft(f.TefeciGeriOdeme(t))) +
                        Dil.L("%5–10'unu payı olarak alır (borçtan düşmez); iki haftayı geçerse payı ikiye katlanır."),
                        Dil.L("Al"), () => f.TefecidenAl(t)));
                }
                else u.Ayarla(Dil.F("{0} eksik", Ft(eksik)));
                if (!tefeci && kremMasaAcik)
                    K.Yazi(uyarilarKok, f.TefeciBorc > 0 ? Dil.F("{0}'ye zaten {1} borcun var.", Faturalar.Tefeci, Ft(f.TefeciBorc)) :
                                        !f.TefeciMusait ? Dil.F("{0} şimdilik borç vermiyor.", Faturalar.Tefeci) : Dil.F("{0} bu kadar büyük borç vermiyor.", Faturalar.Tefeci),
                           "k-soluk", "k-sar", "km-dokum-yazi");
            }
            if (f.Gecikmis != null)
                K.UyariSeridi(uyarilarKok).Ayarla(Dil.F("Tahsilatçı bu gece kârının %{0:0}'ini alacak", f.TahsilatciBuGece * 100f));
            if (masaIflasOnay)
                K.UyariSeridi(uyarilarKok).Ayarla(Dil.L("İflas et") + ": " + Dil.F("+{0} puan · kayıt silinir", f.BekleyenTecrube));

            var alt = K.Sira(ic, "km-alt");
            // İflas et: ilk zorunlu iflastan sonra, iki basışta
            if (Tecrube.Veri.elleIflas && !f.Ozgur)
                K.Dugme(alt, masaIflasOnay ? Dil.L("Emin misin?") : Dil.L("İflas et"), () =>
                {
                    if (!MasaTikSerbest()) return;
                    if (!masaIflasOnay) { masaIflasOnay = true; return; }
                    masaIflasOnay = false;
                    faturaKagidiAcik = false;
                    deferred = () => f.IflasEt(false);
                }, "km-yan", "km-tehlike");
            bool odenir = !x.kapandi;
            var kapat = K.Dugme(alt, Dil.L("Kapat"), () => faturaKagidiAcik = false, "k-ara", odenir ? "km-yan" : "k-byk");
            if (!odenir) { kapat.AddToClassList("k-ana"); kapat.AddToClassList("k-esnek"); return; }
            var ode = K.Al(alt, () => { f.Ode(x); masaIflasOnay = false; }, true);
            ode.kok.AddToClassList("k-esnek");
            ode.kok.AddToClassList("k-ara");
            ode.Ayarla(x.Kalan, eco.FreeCash, null, Dil.L("Öde"));
        }

        /// <summary>Kuruluş faturaları küçük duraklar olarak: ödenen yeşil, geciken kırmızı, gelmeyen soluk; oklar bütün faturalarda gezer.</summary>
        void FaturaKremYolu(VisualElement ic, Faturalar f, Fatura secili)
        {
            int n = f.Liste.Count, i = f.Liste.IndexOf(secili);
            if (n == 0) return;
            void Git(int k) { if (k < 0 || k >= n) return; faturaSeciliNo = f.Liste[k].no; masaIflasOnay = false; }
            var s = K.Sira(ic, "km-yol");
            var sol = K.SimgeliDugme(s, "ok", null, () => Git(i - 1), "km-ok", "sol").kok;
            sol.SetEnabled(i > 0);
            K.Bosluk(s);
            if (f.Ozgur) K.Yazi(s, (i + 1) + " / " + n, "k-orta");
            else
                for (int no = 1; no <= Faturalar.SonFatura; no++)
                {
                    int k = f.Liste.FindIndex(z => z.no == no);
                    var z0 = k >= 0 ? f.Liste[k] : null;
                    var d = U.El(s, "km-durak", z0 == null ? "yok" : z0.kapandi ? "odendi" : f.KalanGun(z0) < 0 ? "gecikti" : "acik");
                    U.Sinif(d, "secili", z0 == secili && z0 != null);
                    if (z0 != null && z0.kapandi) K.Simge(d, "tik", 24f); else K.Yazi(d, no.ToString());
                    if (z0 != null) U.Tikla(d, () => Git(k));
                }
            K.Bosluk(s);
            K.SimgeliDugme(s, "ok", null, () => Git(i + 1), "km-ok").kok.SetEnabled(i < n - 1);
        }

        // ------------------------------------------------------------------ dönüşüm (iflastan sonra)

        void DonusumKremKur(GameEvent ev)
        {
            var d = ev.veri as long[];
            if (d == null || d.Length < 5) throw new InvalidOperationException("dönüşüm verisi yok");   // dil:yok
            long sayi = d[0], odenen = d[1], puan = d[2], toplam = d[3], dongu = d[4];
            var ic = KremMasaKart("bil_kupa", Dil.L("Döngü kapandı"), Dil.F("{0}. döngü başlıyor", dongu), true);
            var s = KremMasaSayilar(ic);
            KremMasaSayi(s, Dil.L("Ödenen fatura"), sayi.ToString());
            KremMasaSayi(s, Dil.L("Tutar"), Ft(odenen));
            KremMasaSayi(s, Dil.L("Tecrübe"), "+" + puan, puan > 0 ? "k-iyi" : null);
            if (kremMasaAcik)
            {
                var k = KremMasaDokum(ic);
                KremMasaMetin(k, sayi > 0 ? Dil.F("{0} fatura ödedin, toplam {1}. Bu {2} tecrübe puanı eder.", sayi, Ft(odenen), puan)
                                          : Dil.L("Hiç fatura ödemeden battın: bu döngüden tecrübe puanı yok. Bir sonrakinde ilk faturayı hemen öde."));
                K.KV(k, Dil.L("toplam puan"), toplam.ToString());
                K.KV(k, Dil.L("Tecrübe"), Dil.L("her 50 € = 1 puan"));
            }
            K.Yazi(ic, Dil.L("Puanları kurulum ekranındaki rozet panosunda harca; yeni şirket daha güçlü başlar."), "k-sar", "ko-metin");
            KremSecenekler(ic, ev, idx => MasaSec(idx));
        }

        // ------------------------------------------------------------------ iflas

        void IflasKremKur(GameEvent ev)
        {
            var o = ev.veri as IflasAkisi.Ozet;
            if (o == null) throw new InvalidOperationException("iflas özeti yok");   // dil:yok
            if (iflasSayfaOlay != ev) { iflasSayfaOlay = ev; iflasSayfa = 0; }
            if (iflasSayfa == 0) IflasOzetiKrem(o); else IflasKalanKrem(o);
        }

        void IflasOzetiKrem(IflasAkisi.Ozet o)
        {
            var ic = KremMasaKart("bil_uyari", Dil.F("{0} battı", o.sirket), o.klasik ? Dil.F("{0}. gün · {1}. döngü bitti", o.gun, o.dongu - 1) : Dil.F("{0}. gün dayandın", o.gun), true);
            var s = KremMasaSayilar(ic);
            KremMasaSayi(s, Dil.L("Dayandığın"), Dil.F("{0} gün", o.gun));
            KremMasaSayi(s, Dil.L("Ödenen fatura"), o.odenenSayi.ToString());
            KremMasaSayi(s, Dil.L("Tecrübe"), "+" + o.puan, o.puan > 0 ? "k-iyi" : null);
            if (o.oncekiEnIyi > 0 && o.odenenSayi > o.oncekiEnIyi)
                KremMasaEtiket(U.Gecirgen(ic, "ko-etiketler", "km-etiketler"), "kupa", Dil.L("yeni rekor!"), "k-iyi");
            K.Yazi(ic, Dil.L("Neden battın: ") + o.neden, "k-sar", "k-kotu", "ko-metin");

            if (kremMasaAcik)
            {
                var d = KremMasaDokum(ic);
                foreach (var x in o.faturalar)
                    K.KV(d, x.ad, x.odendi ? Dil.F("{0} · ödendi", Ft(x.tutar)) : Dil.F("{0} · ödenemedi", Ft(x.tutar)), x.odendi ? "k-iyi" : "k-kotu");
                if (o.faturalar.Count > 0) K.Cizgi(d);
                if (o.hedefPuan > 0) KremMasaMetin(d, Dil.F("faturalardan {0} + hedeflerden {1}", o.puan - o.hedefPuan, o.hedefPuan));
                KremMasaMetin(d, o.puan > 0
                    ? Dil.F("Faturalara ödediğin her 50 € kalıcı 1 tecrübe puanı oldu. Toplam harcanabilir puanın: {0}.", o.toplamPuan)
                    : o.odenenSayi > 0 ? Dil.F("Ödediğin {0} tecrübe puanına yetmedi (her 50 € = 1 puan). Bir sonrakinde daha çok fatura öde.", Ft(o.odenen))
                    : Dil.L("Bu döngüde fatura ödenmediği için tecrübe puanı yok. Bir sonrakinde ilk faturayı hemen öde."));
            }
            var alt = K.Sira(ic, "km-alt");
            K.Dugme(alt, Dil.L("Devam"), () => { if (MasaTikSerbest()) { iflasSayfa = 1; kremMasaAcik = false; } }, "k-ana", "k-byk", "k-esnek");
        }

        static void KremIflasSatiri(VisualElement ust, string simge, string ad, string deger, string ton = null)
        {
            var s = K.Sira(ust, "km-satir");
            K.Simge(s, simge, 25f);
            K.Yazi(s, ad, "k-soluk", "k-tek", "k-esnek", "k-ara");
            K.Ton(K.Yazi(s, deger, "k-sabit", "k-ara"), ton);
        }

        void IflasKalanKrem(IflasAkisi.Ozet o)
        {
            var ic = KremMasaKart("bil_kupa", Dil.L("Ne kalır, ne gider"), o.klasik ? Dil.F("{0}. döngü başlıyor", o.dongu) : Dil.L("yeni şirket"), false, 820f);
            var iki = K.Sira(ic, "km-iki");

            var kalir = K.Kart(iki, "km-liste", "kalir");
            K.Yazi(kalir, Dil.L("Kalır"), "k-orta", "k-iyi");
            var tv = Tecrube.Veri;
            int rozet = 0; foreach (var r in tv.rozet) if (r) rozet++;
            int perk = 0; foreach (var lv in Marka.Veri.seviye) perk += lv;
            KremIflasSatiri(kalir, "itibar", Dil.L("Tecrübe puanı"), o.toplamPuan.ToString(), "k-iyi");
            KremIflasSatiri(kalir, "kupa", Dil.L("Rozetler"), $"{rozet} / {Tecrube.RozetAdlari.Length}");
            KremIflasSatiri(kalir, "yukari", Dil.L("Marka geliştirmeleri"), Dil.F("{0} seviye", perk));
            KremIflasSatiri(kalir, "bayrak", Dil.L("En iyi döngü"), tv.enIleriFatura > 0 ? Dil.F("{0} fatura", tv.enIleriFatura) : "–");
            KremIflasSatiri(kalir, "kart", Dil.L("Şirket adı ve renkleri"), Dil.L("istersen aynı"));

            var gider = K.Kart(iki, "km-liste", "son");
            K.Yazi(gider, Dil.L("Sıfırlanır"), "k-orta", "k-kotu");
            KremIflasSatiri(gider, "para", Dil.L("Kasa"), Ft(o.kasa), o.kasa < 0 ? "k-kotu" : null);
            KremIflasSatiri(gider, "kask", Dil.L("Kuryeler"), o.kurye.ToString());
            KremIflasSatiri(gider, "dukkan", Dil.L("Dükkân sözleşmeleri"), o.dukkan.ToString());
            KremIflasSatiri(gider, "rota", Dil.L("Açık bölgeler"), o.bolge.ToString());
            KremIflasSatiri(gider, "cark", Dil.L("Geliştirme"), Dil.L("sıfır"));
            KremIflasSatiri(gider, "fis", Dil.L("Faturalar"), Dil.L("1. faturadan"));

            bool pano = o.klasik && o.toplamPuan > 0;
            K.Yazi(ic, pano ? Dil.L("Sırada tecrübe panosu: puanlarını rozetlere ve marka geliştirmelerine harca, sonra yeni şirketi tek tıkla kur.")
                            : Dil.L("Sırada yeni şirket: aynı ad ve renklerle tek tıkla kurabilirsin."), "k-sar", "ko-metin");
            var alt = K.Sira(ic, "km-alt");
            K.Dugme(alt, Dil.L("Geri"), () => { if (MasaTikSerbest()) iflasSayfa = 0; }, "km-yan");
            if (pano) K.Dugme(alt, Dil.L("Tecrübe panosuna geç"), () => MasaSec(0), "k-ana", "k-byk", "k-esnek", "k-ara");
            else
            {
                K.Dugme(alt, Dil.L("Adı ve rengi değiştir"), () => MasaSec(0), "k-ara", "km-yan");
                K.Dugme(alt, Dil.L("Hemen başla"), () => { IflasAkisi.HemenBasla = true; MasaSec(0); }, "k-ana", "k-byk", "k-esnek", "k-ara");
            }
        }
    }
}
