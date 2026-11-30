using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Masa ekranları (u88, Bills Must Be Paid'in ekran düzeni): olay kartı yerine tam ekran çizilen görünümler.
    ///  • Gün sonu ("GÜN BİTTİ!"): solda teslimat ve para dökümü, sağda günün kuryesi ve kasa, sağ kenarda 12 faturalık ilerleme
    ///    listesi; altta tek sıra büyük düğme: Geliştirmeler · kırmızı fatura düğmesi (tutar, kalan gün) · Devam · Çift ya da hiç.
    ///  • Kâğıt fatura: masanın üstünde daktiloyla yazılmış fatura (kurum, tutar, son gün), altında Öde ve Vinnie'yi ara,
    ///    kenarda İflas et. Hem olay olarak (ilk fatura, büyük fatura, vergi dairesi) hem de elle açılır (üst çubuktaki fatura
    ///    hapı, gün sonundaki kırmızı düğme, Finans kartı, ağaçtaki Faturalar sekmesi). Elle açıkken oyun durur.
    ///  • "BİRİNİ SEÇ": fatura ödeyince kartlar yan yana; her kartta simge, süre, açıklama ve "şimdi → seçersen" satırı.
    ///  • Dönüşüm (iflas): "N fatura ödedin, toplam X. Bu Y tecrübe puanı eder." kutusu, siyah zeminde.
    /// Hangi görünüm olduğunu olay söyler (GameEvent.gorunum); seçenekler aynı kalır (test botu ve klavye onları kullanır).
    /// Bir görünüm kurulurken hata çıkarsa o olay eski olay kartıyla gösterilir: oyun takılmaz.
    /// Görünüm Kurye.uss'te ("masa-" sınıfları).
    /// </summary>
    public partial class GameUI
    {
        VisualElement masaPerde;
        string masaImza = "";
        GameEvent masaHataliOlay;
        GameEvent masaCiziliOlay;         // şu an çizili olay (düğmeler bunu seçer)
        bool masaCiziliElle;
        bool faturaKagidiAcik;
        int faturaSeciliNo = -1;          // elle açıkken gösterilen faturanın numarası (-1: sıradaki)
        bool gunSonuAyrinti;
        bool masaIflasOnay;

        float masaSonTik = -10f;

        /// <summary>
        /// Aç-kapa ve iki tıkla onaylanan düğmeler için: aynı tıklama iki kez gelirse (hızlı çift tık) ikincisi sayılmaz.
        /// Yoksa "İflas et"in onayı tek tıkla geçebilir ya da "Ayrıntılı rapor" açılıp hemen kapanır.
        /// </summary>
        bool MasaTikSerbest()
        {
            float t = Time.unscaledTime;
            if (t - masaSonTik < 0.35f) return false;
            masaSonTik = t;
            return true;
        }

        static readonly Color MasaAltin = new Color32(214, 170, 104, 255);
        static readonly Color MasaKirmizi = new Color32(176, 52, 44, 255);
        static readonly Color MasaMurekkep = new Color32(28, 24, 20, 255);
        static readonly Color MasaKagitKirmizi = new Color32(150, 36, 28, 255);

        /// <summary>Bu olay masa görünümüyle mi çizilir?</summary>
        bool MasaOlayi(GameEvent ev) => ev != null && !string.IsNullOrEmpty(ev.gorunum) && ev != masaHataliOlay;

        bool FaturaKagidiAcilabilir => Faturalar.I != null && Faturalar.Etkin && Faturalar.I.Liste.Count > 0;

        /// <summary>Kâğıt faturayı aç (üst çubuk, gün sonu, Finans kartı, ağaç).</summary>
        void FaturaKagidiniAc(int no = -1)
        {
            if (!FaturaKagidiAcilabilir) { financePage = 0; SekmeyeGit(Tab.Finans); return; }
            faturaSeciliNo = no;
            masaIflasOnay = false;
            faturaKagidiAcik = true;
            panelOpen = false;
        }

        void MasaKur()
        {
            masaPerde = U.El(katUst, "masa-perde");
            masaPerde.RegisterCallback<ClickEvent>(e => e.StopPropagation());
            U.Goster(masaPerde, false);
            EventManager.Durdur = () => faturaKagidiAcik;
        }

        /// <summary>UiModalYenile'den her kare. Döndürdüğü: masa bir olayı çiziyor (olay kartı gizlenir).</summary>
        bool MasaYenile(bool agir)
        {
            var ev = EventManager.I != null ? EventManager.I.Current : null;
            if (faturaKagidiAcik && (!FaturaKagidiAcilabilir || fotoModu)) faturaKagidiAcik = false;
            bool olay = MasaOlayi(ev);
            bool elle = !olay && ev == null && faturaKagidiAcik;
            U.Goster(masaPerde, olay || elle);
            if (!olay && !elle) { masaImza = ""; masaCiziliOlay = null; masaCiziliElle = false; return false; }
            bool degisti = (olay ? ev : null) != masaCiziliOlay || elle != masaCiziliElle;
            if (!agir && !degisti && masaImza != "") return olay;

            string imza = MasaImzasi(ev, olay);
            if (imza == masaImza && !degisti) return olay;
            try
            {
                masaCiziliOlay = olay ? ev : null;
                masaCiziliElle = elle;
                masaPerde.Clear();
                masaPerde.EnableInClassList("siyah", olay && ev.gorunum == "donusum");
                masaPerde.EnableInClassList("fatura-gorunumu", !olay || ev.gorunum == "fatura");
                if (olay)
                    switch (ev.gorunum)
                    {
                        case "gunsonu": GunSonuKur(ev); break;
                        case "kartsec": KartSecKur(ev); break;
                        case "fatura": FaturaKagidiKur(ev, ev.veri as Fatura); break;
                        case "donusum": DonusumKur(ev); break;
                        default: throw new InvalidOperationException("bilinmeyen görünüm: " + ev.gorunum);
                    }
                else FaturaKagidiKur(null, SeciliFatura());
                masaImza = imza;
            }
            catch (Exception ex)
            {
                UiHata("masa ekranı (" + (olay ? ev.gorunum : "fatura") + ")", ex);
                masaPerde.Clear();
                U.Goster(masaPerde, false);
                masaImza = "";
                masaCiziliOlay = null;
                if (olay) { masaHataliOlay = ev; return false; }   // bu olay eski kartla gösterilsin
                faturaKagidiAcik = false;
                return false;
            }
            return olay;
        }

        /// <summary>Ekranı yeniden kurmak gereken her şey (oyun bu ekranlarda durduğu için seyrek değişir).</summary>
        string MasaImzasi(GameEvent ev, bool olay)
        {
            var sb = new System.Text.StringBuilder();
            sb.Append(olay ? ev.GetHashCode().ToString() + ev.gorunum : "elle" + faturaSeciliNo);
            sb.Append('|').Append(gunSonuAyrinti).Append(masaIflasOnay);
            var e = EconomyManager.I;
            if (e != null) sb.Append('|').Append(e.money).Append('|').Append(e.FreeCash);
            var f = Faturalar.I;
            if (f != null && Faturalar.Etkin)
            {
                sb.Append('|').Append(f.OdenenSayi).Append(f.Liste.Count).Append(f.TefeciBorc).Append(f.KumarBugunOynandi).Append(f.TefeciMusait);
                foreach (var x in f.Liste) sb.Append(x.kapandi ? 'k' : 'a').Append(x.odenen);
            }
            sb.Append('|').Append(Tecrube.Veri.elleIflas);
            return sb.ToString();
        }

        /// <summary>Olayın seçeneğini seç (bir sonraki Update'te, olay kartındaki gibi) ve ardından bir şey yap.</summary>
        void MasaSec(int idx, Action sonra = null)
        {
            var e = masaCiziliOlay;
            if (e == null) return;
            deferred = () =>
            {
                if (EventManager.I.Current == e && idx >= 0 && idx < e.choices.Count) EventManager.I.Choose(idx);
                sonra?.Invoke();
            };
        }

        // ------------------------------------------------------------------ ortak parçalar

        static Label MasaYazi(VisualElement ust, string metin, params string[] siniflar) => U.Yazi(ust, metin, siniflar);

        static Label MasaKalin(VisualElement ust, string metin, params string[] siniflar) => U.Kalin(ust, metin, siniflar);

        /// <summary>Büyük, altın yazılı düğme (alt satırdaki düğmeler). alt: ikinci satır (kırmızı fatura düğmesinde "3 gün kaldı").</summary>
        Button MasaDugme(VisualElement ust, string metin, string alt, Action tik, params string[] siniflar)
        {
            var b = new Button(tik);
            b.AddToClassList("masa-dg");
            foreach (var s in siniflar) if (!string.IsNullOrEmpty(s)) b.AddToClassList(s);
            b.focusable = false;
            b.RegisterCallback<ClickEvent>(e => e.StopPropagation());
            b.text = "";
            var ust1 = MasaKalin(b, metin, "masa-dg-yazi");
            ust1.pickingMode = PickingMode.Ignore;
            if (!string.IsNullOrEmpty(alt)) MasaYazi(b, alt, "masa-dg-alt").pickingMode = PickingMode.Ignore;
            ust.Add(b);
            return b;
        }

        /// <summary>Satır: solda ad, sağda değer (gün sonu paneli).</summary>
        static Label MasaSatir(VisualElement ust, string ad, string deger, Color? renk = null, bool buyuk = false)
        {
            var s = U.El(ust, "masa-satir");
            if (buyuk) s.AddToClassList("buyuk");
            MasaKalin(s, ad, "masa-satir-ad");
            var d = MasaKalin(s, deger, "masa-satir-deger");
            if (renk.HasValue) U.Renk(d, renk.Value);
            return d;
        }

        /// <summary>Sağ üst: kasa ve tecrübe hapları.</summary>
        void MasaHaplar(VisualElement ust)
        {
            var k = U.Gecirgen(ust, "masa-haplar");
            var e = EconomyManager.I;
            if (e != null)
            {
                var h = U.El(k, "masa-hap");
                U.Simge(h, Icons.Kind.Wallet, Color.white, 22f);
                MasaKalin(h, Ft(e.money), "masa-hap-yazi");
            }
            var f = Faturalar.I;
            if (f != null && Faturalar.Etkin)
            {
                var h = U.El(k, "masa-hap");
                U.Simge(h, Icons.Kind.Star, Color.white, 22f);
                MasaKalin(h, $"{Tecrube.Veri.puan}  +{f.BekleyenTecrube}", "masa-hap-yazi");
            }
        }

        /// <summary>
        /// 12 faturalık ilerleme listesi (Bills Must Be Paid'deki seviye listesi): ödenenler yeşil tikli, açık olan altın çerçeveli,
        /// gecikmiş kırmızı, henüz gelmeyenler "???" ve kilitli. tik doluysa satırlar tıklanır (elle açılan kâğıt faturada).
        /// </summary>
        void FaturaListesi(VisualElement ust, Fatura secili, Action<Fatura> tik)
        {
            var f = Faturalar.I;
            if (f == null || !Faturalar.Etkin) return;
            var kap = U.El(ust, "masa-fl");
            MasaKalin(kap, "FATURALAR", "masa-fl-baslik");
            var sozluk = new Dictionary<int, Fatura>();
            foreach (var x in f.Liste) sozluk[x.no] = x;
            for (int no = 1; no <= Faturalar.SonFatura; no++)
            {
                var satir = U.El(kap, "masa-fl-satir");
                if (!sozluk.TryGetValue(no, out var x))
                {
                    satir.AddToClassList("kilitli");
                    MasaKalin(satir, $"{no}.", "masa-fl-no");
                    MasaYazi(satir, "???", "masa-fl-ad");
                    MasaYazi(satir, "Kilitli", "masa-fl-durum");
                    continue;
                }
                int kalan = f.KalanGun(x);
                string durum;
                if (x.kapandi) { satir.AddToClassList("odendi"); durum = "✓"; }
                else if (kalan < 0) { satir.AddToClassList("gecikti"); durum = $"{-kalan} gün gecikti"; }
                else { satir.AddToClassList("acik"); durum = kalan == 0 ? "bugün" : kalan + " gün"; }
                if (x == secili) satir.AddToClassList("secili");
                MasaKalin(satir, $"{no}.", "masa-fl-no");
                MasaYazi(satir, x.ad, "masa-fl-ad");
                MasaKalin(satir, durum, "masa-fl-durum");
                // ödenen kısmın çubuğu
                var cb = U.El(satir, "masa-fl-cubuk");
                var dolu = U.El(cb, "masa-fl-cubuk-dolu");
                float oran = x.kapandi ? 1f : x.tutar > 0 ? Mathf.Clamp01(x.odenen / (float)x.tutar) : 0f;
                dolu.style.width = new Length(oran * 100f, LengthUnit.Percent);
                if (tik != null)
                {
                    var xx = x;
                    U.Tikla(satir, () => tik(xx));
                    satir.AddToClassList("tiklanir");
                }
            }
            if (f.Ozgur) MasaKalin(kap, "Özgürsün: bütün faturalar ödendi", "masa-fl-ozgur");
        }

        // ------------------------------------------------------------------ gün sonu

        void GunSonuKur(GameEvent ev)
        {
            var v = ev.veri as GunSonuVerisi;
            if (v == null) throw new InvalidOperationException("gün sonu verisi yok");
            var f = Faturalar.I;
            bool fat = f != null && Faturalar.Etkin;

            MasaHaplar(masaPerde);
            var kok = U.Gecirgen(masaPerde, "masa-orta");
            var bas = U.Gecirgen(kok, "masa-baslik-satir");
            bool iyi = v.net >= 0;
            MasaKalin(bas, iyi ? "GÜN" : "ZOR", "masa-baslik");
            MasaKalin(bas, iyi ? "BİTTİ!" : "BİR GÜN!", "masa-baslik", "soluk-baslik");
            MasaYazi(kok, v.tarih, "masa-alt-baslik");

            var govde = U.Gecirgen(kok, "masa-govde");
            // Sol: teslimat ve para
            var sol = U.El(govde, "masa-panel", "genis");
            MasaSatir(sol, "Teslimat", v.teslimat + " paket");
            Color iptalRenk = v.iptalOrani > 0.05f ? U.Kotu : v.iptalOrani > 0.02f ? U.Uyari : U.Iyi;
            MasaSatir(sol, "İptal", v.iptal > 0 ? $"{v.iptal} · %{v.iptalOrani * 100f:0}" : "0", iptalRenk);
            MasaSatir(sol, "Gelir", Ft(v.gelir));
            var cipler = U.Gecirgen(sol, "masa-cipler");
            MasaCip(cipler, Icons.Kind.Shops, "Komisyon", v.komisyon);
            MasaCip(cipler, Icons.Kind.Orders, "Ücret", v.ucret);
            if (v.digerGelir > 0) MasaCip(cipler, Icons.Kind.Coins, "Diğer", v.digerGelir);
            MasaSatir(sol, "Gider", Ft(v.gider));
            if (v.kuryeHakedis > 0) MasaYazi(sol, $"bunun {Ft(v.kuryeHakedis)}'ı kurye hakedişi", "masa-not");
            U.El(sol, "masa-ayrac");
            MasaSatir(sol, "Net kâr", (v.net >= 0 ? "+" : "−") + Ft(Math.Abs(v.net)), v.net >= 0 ? U.Iyi : U.Kotu, true);

            // Sağ: günün kuryesi, itibar, kasa
            var sag = U.Gecirgen(govde, "masa-sag");
            var p1 = U.El(sag, "masa-panel");
            MasaKalin(p1, "GÜNÜN KURYESİ", "masa-etiket");
            if (!string.IsNullOrEmpty(v.gununKuryesi))
            {
                var ks = U.Gecirgen(p1, "masa-kurye");
                U.Simge(ks, Icons.Kind.Couriers, Color.white, 40f);
                var kk = U.Gecirgen(ks, "kolon");
                MasaKalin(kk, v.gununKuryesi, "masa-kurye-ad");
                MasaYazi(kk, v.gununKuryesiPaket + " paket", "masa-not");
            }
            else MasaYazi(p1, "Bugün teslimat yok.", "masa-not");
            if (v.itibarVar)
            {
                string ok = v.itibarDegisim > 0.005f ? " ▲" : v.itibarDegisim < -0.005f ? " ▼" : "";
                Color ir = v.itibarDegisim < -0.02f ? U.Kotu : v.itibarDegisim > 0.02f ? U.Iyi : U.YaziRengi;
                MasaSatir(p1, "İtibar", $"{v.itibar:0.00}{ok}", ir);
            }
            var p2 = U.El(sag, "masa-panel");
            MasaKalin(p2, "KASA", "masa-etiket");
            MasaKalin(p2, Ft(v.kasa), "masa-kasa");
            if (v.kasaDegisimVar)
                U.Renk(MasaYazi(p2, "dünden " + (v.kasaDegisim >= 0 ? "+" : "−") + Ft(Math.Abs(v.kasaDegisim)), "masa-not"),
                       v.kasaDegisim >= 0 ? U.Iyi : U.Kotu);
            MasaSatir(p2, "Harcanabilir", Ft(v.serbest), v.serbest < 0 ? U.Kotu : (Color?)null);

            if (fat) FaturaListesi(masaPerde, f.Siradaki, null);

            // Ayrıntılı rapor (eski kartın metni)
            if (gunSonuAyrinti)
            {
                var kay = new ScrollView(ScrollViewMode.Vertical);
                kay.AddToClassList("masa-rapor");
                kay.horizontalScrollerVisibility = ScrollerVisibility.Hidden;
                kok.Add(kay);
                var t = MasaYazi(kay, ev.body ?? "", "masa-rapor-yazi");
                t.enableRichText = true;
            }

            // Alt satır: büyük düğmeler
            var alt = U.Gecirgen(kok, "masa-dugmeler");
            MasaDugme(alt, "Geliştirmeler", null, () => MasaSec(0, () => SekmeyeGit(Tab.Gelistirmeler)));
            var s = fat ? f.Siradaki : null;
            if (s != null)
            {
                int g = f.KalanGun(s);
                string gy = g < 0 ? $"{-g} gün gecikti" : g == 0 ? "Bugün son gün" : $"{g} gün kaldı";
                var fb = MasaDugme(alt, Ft(s.Kalan), gy, () => MasaSec(0, () => FaturaKagidiniAc(s.no)), "kirmizi");
                var u1 = U.Simge(fb, Icons.Kind.Warning, Color.white, 22f, "masa-dg-uyari", "sol");
                var u2 = U.Simge(fb, Icons.Kind.Warning, Color.white, 22f, "masa-dg-uyari", "sag");
                u1.pickingMode = u2.pickingMode = PickingMode.Ignore;
            }
            MasaDugme(alt, "Devam", null, () => MasaSec(0));
            if (fat && !f.KumarBugunOynandi)
            {
                long serbest = Math.Max(0L, EconomyManager.I.FreeCash);
                long bahis = serbest / 4 / 4000 * 4000;
                if (bahis > 0)
                    MasaDugme(alt, "Çift ya da hiç", Ft(bahis), () => AskConfirm("Çift ya da hiç",
                        $"Harcanabilir paranın dörtte biri, {Ft(bahis)} ortaya konacak. %{f.KumarSansi * 100f:0} ihtimalle iki katı geri gelir, yoksa gider. Günde bir kez.",
                        "At", () => f.CiftYaDaHic(bahis)));
            }

            var linkler = U.Gecirgen(kok, "masa-linkler");
            U.Tikla(MasaYazi(linkler, gunSonuAyrinti ? "Ayrıntıları gizle ▲" : "Ayrıntılı rapor ▼", "masa-link"),
                    () => { if (MasaTikSerbest()) gunSonuAyrinti = !gunSonuAyrinti; });
            if (ev.choices.Count > 1)
                U.Tikla(MasaYazi(linkler, "Gün sonu ekranını kapat (Ayarlar'dan açılır)", "masa-link"), () => MasaSec(1));
        }

        void MasaCip(VisualElement ust, Icons.Kind k, string ad, long deger)
        {
            var c = U.Gecirgen(ust, "masa-cip");
            U.Simge(c, k, Color.white, 20f);
            MasaKalin(c, Ft(deger), "masa-cip-deger");
            MasaYazi(c, ad, "masa-cip-ad");
        }

        // ------------------------------------------------------------------ birini seç

        void KartSecKur(GameEvent ev)
        {
            var kartlar = ev.veri as List<KartGorunumu>;
            if (kartlar == null || kartlar.Count != ev.choices.Count) throw new InvalidOperationException("kart görünümleri seçeneklerle uyuşmuyor");
            MasaHaplar(masaPerde);
            var kok = U.Gecirgen(masaPerde, "masa-orta");
            MasaKalin(kok, "BİRİNİ SEÇ", "masa-baslik", "altin");
            var f = Faturalar.I;
            MasaYazi(kok, f != null ? $"{f.OdenenSayi}. fatura ödendi · kalıcı kartlar döngü bitene kadar sürer" : ev.body, "masa-alt-baslik");
            var sira = U.Gecirgen(kok, "masa-kartlar");
            for (int i = 0; i < kartlar.Count; i++)
            {
                var k = kartlar[i];
                int idx = i;
                var kart = U.El(sira, "masa-kart");
                U.Tikla(kart, () => MasaSec(idx));
                var ust = U.Gecirgen(kart, "masa-kart-ust");
                MasaKalin(ust, k.ad, "masa-kart-ad");
                var sg = U.Gecirgen(kart, "masa-kart-simge-kap");
                U.Simge(sg, (Icons.Kind)k.simge, Color.white, 84f, "masa-kart-simge");
                var tc = MasaKalin(kart, k.sure, "masa-kart-sure");
                tc.AddToClassList(k.tur == 0 ? "kalici" : k.tur == 1 ? "gecici" : "anlik");
                U.El(kart, "masa-kart-cizgi").pickingMode = PickingMode.Ignore;
                MasaKalin(kart, k.aciklama, "masa-kart-aciklama");
                if (!string.IsNullOrEmpty(k.once))
                {
                    var os = U.Gecirgen(kart, "masa-kart-once");
                    MasaYazi(os, k.oncekiAd, "masa-kart-once-ad");
                    MasaKalin(os, k.once, "masa-kart-once-deger");
                    MasaKalin(os, " → ", "masa-kart-ok");
                    MasaKalin(os, k.sonra, "masa-kart-sonra");
                }
            }
            MasaYazi(kok, "Bir karta tıkla", "masa-not", "masa-orta-not");
        }

        // ------------------------------------------------------------------ kâğıt fatura

        Fatura SeciliFatura()
        {
            var f = Faturalar.I;
            if (f == null) return null;
            if (faturaSeciliNo > 0) foreach (var x in f.Liste) if (x.no == faturaSeciliNo) return x;
            if (f.Siradaki != null) return f.Siradaki;
            return f.Liste.Count > 0 ? f.Liste[f.Liste.Count - 1] : null;
        }

        static Font masaDaktilo;
        static bool masaDaktiloDenendi;

        /// <summary>Kâğıt faturanın daktilo yazısı: bilgisayardaki eş aralıklı bir yazı tipi (yoksa arayüz yazısı).</summary>
        static void Daktilo(TextElement t, bool kalin = false)
        {
            if (!masaDaktiloDenendi)
            {
                masaDaktiloDenendi = true;
                try
                {
                    var kurulu = new HashSet<string>(Font.GetOSInstalledFontNames());
                    foreach (var n in new[] { "Courier New", "Consolas", "Lucida Console", "DejaVu Sans Mono", "Menlo", "Courier" })
                        if (kurulu.Contains(n)) { masaDaktilo = Font.CreateDynamicFontFromOSFont(n, 18); break; }
                }
                catch (Exception) { masaDaktilo = null; }
            }
            if (masaDaktilo != null) t.style.unityFontDefinition = new StyleFontDefinition(FontDefinition.FromFont(masaDaktilo));
            t.style.unityFontStyleAndWeight = kalin ? FontStyle.Bold : FontStyle.Normal;
        }

        static Label KagitYazi(VisualElement ust, string metin, string sinif, bool kalin = false)
        {
            var l = U.Yazi(ust, metin, sinif);
            Daktilo(l, kalin);
            return l;
        }

        /// <summary>Elle açılan kâğıt faturanın üst sekmeleri (Bills Must Be Paid'deki Bills · Skill Tree · ... gibi).</summary>
        void MasaSekmeler(VisualElement ust)
        {
            var s = U.Gecirgen(ust, "masa-sekmeler");
            void Sekme(string ad, bool secili, Action tik)
            {
                var l = MasaKalin(s, ad, "masa-sekme");
                if (secili) l.AddToClassList("secili");
                else U.Tikla(l, tik);
            }
            Sekme("Faturalar", true, null);
            Sekme("Gelişim ağacı", false, () => { faturaKagidiAcik = false; SekmeyeGit(Tab.Gelistirmeler); });
            Sekme("Finans", false, () => { faturaKagidiAcik = false; financePage = 0; SekmeyeGit(Tab.Finans); });
            Sekme("Kuryeler", false, () => { faturaKagidiAcik = false; SekmeyeGit(Tab.Kuryeler); });
        }

        /// <summary>Kâğıt fatura. ev doluysa olayın seçenekleri düğme olur ve sağda olayın metni; değilse Öde / Vinnie / İflas.</summary>
        void FaturaKagidiKur(GameEvent ev, Fatura x)
        {
            var f = Faturalar.I;
            if (x == null || f == null) throw new InvalidOperationException("fatura yok");
            bool elle = ev == null;
            if (elle) MasaSekmeler(masaPerde);
            MasaHaplar(masaPerde);
            FaturaListesi(masaPerde, x, elle ? (Action<Fatura>)(y => { faturaSeciliNo = y.no; masaIflasOnay = false; }) : null);

            var kok = U.Gecirgen(masaPerde, "masa-orta", "fatura");
            var ortaSatir = U.Gecirgen(kok, "masa-kagit-satir");

            // Önceki / sonraki fatura okları (elle)
            int i = f.Liste.IndexOf(x);
            if (elle)
            {
                var onceki = MasaKalin(ortaSatir, "◀", "masa-ok");
                if (i > 0) { var p = f.Liste[i - 1]; U.Tikla(onceki, () => { faturaSeciliNo = p.no; masaIflasOnay = false; }); }
                else onceki.AddToClassList("pasif");
            }

            var kagit = U.El(ortaSatir, "masa-kagit");
            KagitYazi(kagit, Faturalar.Kurum(x).ToUpper(new System.Globalization.CultureInfo("tr-TR")), "kagit-kurum");
            var bs = U.Gecirgen(kagit, "kagit-baslik-satir");
            KagitYazi(bs, x.ad, "kagit-baslik", true);
            KagitYazi(bs, "····" + (1000 + (x.no * 7919 + 4275) % 9000), "kagit-no");
            U.El(kagit, "kagit-cizgi");
            var not = KagitYazi(kagit, "Bildirim: Faturalar ödenmeli, yoksa varacağın yer " +
                                       "<color=#962418>iflas</color> olur...", "kagit-not");
            not.enableRichText = true;
            if (!string.IsNullOrEmpty(x.aciklama)) KagitYazi(kagit, x.aciklama, "kagit-aciklama");
            U.El(kagit, "kagit-cizgi");
            KagitYazi(kagit, x.kapandi ? "Ödenen tutar" : "Ödenecek tutar", "kagit-etiket", true);
            KagitYazi(kagit, Ft(x.kapandi ? x.tutar : x.Kalan), "kagit-tutar", true);
            if (!x.kapandi && x.odenen > 0) KagitYazi(kagit, $"(toplam {Ft(x.tutar)}, {Ft(x.odenen)} ödendi)", "kagit-aciklama");
            U.El(kagit, "kagit-cizgi");
            int kalan = f.KalanGun(x);
            KagitYazi(kagit, "Son ödeme", "kagit-etiket", true);
            KagitYazi(kagit, x.kapandi ? "—" : kalan < 0 ? $"{-kalan} gün gecikti" : kalan == 0 ? "Bugün" : $"{kalan} gün", "kagit-gun", true);
            KagitYazi(kagit, "LÜTFEN ÖDEMEYİ ZAMANINDA YAPINIZ", "kagit-alt");
            if (x.kapandi) KagitYazi(kagit, "ÖDENDİ", "kagit-damga", true).AddToClassList("yesil");
            else if (kalan < 0) KagitYazi(kagit, "GECİKTİ", "kagit-damga", true);
            else if (x.son) KagitYazi(kagit, "SON FATURA", "kagit-damga", true).AddToClassList("altin");

            if (elle)
            {
                var sonraki = MasaKalin(ortaSatir, "▶", "masa-ok");
                if (i >= 0 && i < f.Liste.Count - 1) { var n = f.Liste[i + 1]; U.Tikla(sonraki, () => { faturaSeciliNo = n.no; masaIflasOnay = false; }); }
                else sonraki.AddToClassList("pasif");
            }

            var dg = U.Gecirgen(kok, "masa-kagit-dugmeler");
            var e = EconomyManager.I;
            if (!elle)
            {
                for (int c = 0; c < ev.choices.Count; c++)
                {
                    int idx = c;
                    MasaDugme(dg, ev.choices[c].label, null, () => MasaSec(idx), c == 0 ? "vurgu" : null);
                }
                if (!string.IsNullOrEmpty(ev.body))
                {
                    var bilgi = U.El(masaPerde, "masa-bilgi");
                    var bb = U.Gecirgen(bilgi, "masa-bilgi-ust");
                    U.Simge(bb, Icons.Kind.Warning, Color.white, 26f);
                    MasaKalin(bb, ev.title, "masa-bilgi-baslik");
                    MasaYazi(bilgi, ev.body, "masa-bilgi-yazi");
                }
                return;
            }

            if (!x.kapandi)
            {
                var ode = MasaDugme(dg, "Öde", Ft(x.Kalan), () => { f.Ode(x); masaIflasOnay = false; }, "vurgu");
                ode.SetEnabled(e.FreeCash >= x.Kalan);
                long eksik = x.Kalan - Math.Max(0L, e.FreeCash);
                if (eksik > 0 && f.TefeciAcik(eksik))
                {
                    long t = f.TefeciTeklif(eksik);
                    MasaDugme(dg, $"{Faturalar.Tefeci}'yi ara", $"{Ft(t)} borç · geri {Ft(f.TefeciGeriOdeme(t))}", () => AskConfirm("Tefeciden borç",
                        $"{Faturalar.Tefeci} {Ft(t)} verir; geri ödemen {Ft(f.TefeciGeriOdeme(t))}. Ödeyene kadar her gece dünkü kârının " +
                        "%5–10'unu payı olarak alır (borçtan düşmez); iki haftayı geçerse payı ikiye katlanır.",
                        "Al", () => f.TefecidenAl(t)));
                }
                else if (eksik > 0)
                    MasaYazi(kok, f.TefeciBorc > 0 ? $"{Faturalar.Tefeci}'ye zaten {Ft(f.TefeciBorc)} borcun var." :
                                  !f.TefeciMusait ? $"{Faturalar.Tefeci} şimdilik borç vermiyor." : $"{Faturalar.Tefeci} bu kadar büyük borç vermiyor.",
                             "masa-not", "masa-orta-not");
                if (eksik > 0) MasaYazi(kok, $"Harcanabilir paran {Ft(Math.Max(0L, e.FreeCash))}: {Ft(eksik)} eksik.", "masa-not", "masa-orta-not");
            }
            if (f.Gecikmis != null)
                U.Renk(MasaYazi(kok, $"Tahsilatçı bu gece dünkü kârının %{f.TahsilatciBuGece * 100f:0}'ini alacak · bu döngüde aldığı {Ft(f.TahsilatciKesilen)}",
                                "masa-not", "masa-orta-not"), U.Kotu);

            // Sağ kenar: İflas et (ilk zorunlu iflastan sonra)
            if (Tecrube.Veri.elleIflas && !f.Ozgur)
            {
                var ifl = MasaDugme(masaPerde, masaIflasOnay ? "Emin misin?" : "İflas et",
                                    masaIflasOnay ? $"+{f.BekleyenTecrube} puan · kayıt silinir" : $"+{f.BekleyenTecrube} tecrübe",
                                    () =>
                                    {
                                        if (!MasaTikSerbest()) return;
                                        if (!masaIflasOnay) { masaIflasOnay = true; return; }
                                        masaIflasOnay = false;
                                        faturaKagidiAcik = false;
                                        deferred = () => f.IflasEt(false);
                                    }, "kirmizi", "masa-iflas");
                ifl.style.position = Position.Absolute;
            }
            var devam = MasaKalin(masaPerde, "Devam", "masa-devam");
            U.Tikla(devam, () => faturaKagidiAcik = false);
        }

        // ------------------------------------------------------------------ dönüşüm (iflas)

        void DonusumKur(GameEvent ev)
        {
            var d = ev.veri as long[];
            if (d == null || d.Length < 5) throw new InvalidOperationException("dönüşüm verisi yok");
            long sayi = d[0], odenen = d[1], puan = d[2], toplam = d[3], dongu = d[4];
            var kok = U.Gecirgen(masaPerde, "masa-orta");
            var kutu = U.El(kok, "masa-donusum");
            U.Simge(kutu, Icons.Kind.Star, Color.white, 96f, "masa-donusum-simge");
            var sag = U.Gecirgen(kutu, "kolon", "esnek");
            MasaKalin(sag, sayi > 0
                ? $"{sayi} fatura ödedin, toplam {Ft(odenen)}. Bu {puan} tecrübe puanı eder. Faturaya ödediğin her 50 € için 1 puan."
                : "Hiç fatura ödemeden battın: bu döngüden tecrübe puanı yok. Bir sonrakinde ilk faturayı hemen öde.", "masa-donusum-yazi");
            MasaYazi(sag, $"Toplam {toplam} puan · {dongu}. döngü başlıyor. Puanları kurulum ekranındaki rozet panosunda harca; " +
                          "yeni şirket daha güçlü başlar.", "masa-donusum-alt");
            var dg = U.Gecirgen(kok, "masa-dugmeler");
            for (int c = 0; c < ev.choices.Count; c++)
            {
                int idx = c;
                MasaDugme(dg, ev.choices[c].label, null, () => MasaSec(idx), c == 0 ? "vurgu" : null);
            }
        }
    }
}
