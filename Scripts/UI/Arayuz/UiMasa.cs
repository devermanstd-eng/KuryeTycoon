using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Masa ekranları (u88; u89'da oyunun kendi diliyle yeniden çizildi): olay kartı yerine tam ekran çizilen görünümler.
    /// Hepsi koyu mürekkep kart, şirket renginde başlık şeridi ve ana düğme; kırmızı yalnız gecikme ve tehlike için.
    ///  • Gün sonu ("Vardiya raporu"): üstte sayı karoları (teslimat, iptal, itibar, günün kuryesi), ortada kazanç dökümü ve
    ///    kasa, altta fatura rotası; alt şeritte Geliştirmeler · Çift ya da hiç · fatura düğmesi · Devam.
    ///  • Fatura kartı: kurum, tutar, son ödeme, ödenen kısım; altında fatura rotası (12 durak). Hem olay olarak (ilk fatura,
    ///    büyük fatura, vergi dairesi; olayın metni kartın sağında) hem de elle açılır (üst çubuktaki fatura hapı, gün sonu,
    ///    Finans kartı, ağaçtaki Faturalar sekmesi). Elle açıkken oyun durur; üstte sekmeler, altta Öde / Vinnie / İflas et.
    ///  • "Bir avantaj seç": fatura ödeyince kartlar yan yana; her kartta simge, süre, açıklama ve "şimdi → seçersen".
    ///  • Dönüşüm (iflas): "Döngü kapandı" kartı: ödenen fatura, toplam ödeme, kazanılan tecrübe.
    /// Fatura rotası: 12 fatura bir teslimat rotasının durakları gibi yan yana (ödenen yeşil tikli, sıradaki şirket renginde,
    /// gecikmiş kırmızı, gelmeyenler soluk); kartın içinde durur, içeriğin üstünü kapatmaz.
    /// Hangi görünüm olduğunu olay söyler (GameEvent.gorunum); seçenekler aynı kalır (test botu ve klavye onları kullanır).
    /// Bir görünüm kurulurken hata çıkarsa o olay eski olay kartıyla gösterilir: oyun takılmaz.
    /// Görünüm Kurye.uss'te ("masa-", "yol-", "fis-" sınıfları).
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
        int iflasSayfa;                   // u133: iflas akışı (0 özet, 1 kalır/gider)
        GameEvent iflasSayfaOlay;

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

            if (degisti) kremMasaAcik = false;
            string imza = MasaImzasi(ev, olay);
            if (imza == masaImza && !degisti) return olay;
            try
            {
                masaCiziliOlay = olay ? ev : null;
                masaCiziliElle = elle;
                masaPerde.Clear();
                masaPerde.EnableInClassList("siyah", olay && (ev.gorunum == "donusum" || ev.gorunum == "iflas"));
                if (U.Krem) MasaKremKur(olay ? ev : null);   // krem: sade ekranlar (Krem/MasaKrem.cs)
                else if (olay)
                    switch (ev.gorunum)
                    {
                        case "gunsonu": GunSonuKur(ev); break;
                        case "kartsec": KartSecKur(ev); break;
                        case "fatura": FaturaKagidiKur(ev, ev.veri as Fatura); break;
                        case "donusum": DonusumKur(ev); break;
                        case "iflas": IflasKur(ev); break;   // u133
                        default: throw new InvalidOperationException("bilinmeyen görünüm: " + ev.gorunum);
                    }
                else FaturaKagidiKur(null, SeciliFatura());
                masaImza = imza;
            }
            catch (Exception ex)
            {
                UiHata(Dil.L("masa ekranı (") + (olay ? ev.gorunum : "fatura") + ")", ex);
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
            sb.Append('|').Append(kremMasaAcik).Append(gunSonuAyrinti).Append(masaIflasOnay).Append(iflasSayfa);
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

        /// <summary>Koyu zeminde okunur şirket rengi (ince çizgi, nokta, çerçeve için).</summary>
        static Color MasaVurgu => U.Okunur(UITheme.Accent);

        static void MasaKenar(VisualElement e, Color c)
        {
            e.style.borderTopColor = c;
            e.style.borderBottomColor = c;
            e.style.borderLeftColor = c;
            e.style.borderRightColor = c;
        }

        /// <summary>Ekranın ortasındaki kart: şirket renginde başlık şeridi (olay kartındaki gibi). Gövdeyi çağıran ekler.</summary>
        VisualElement MasaKart(VisualElement ust, string baslik, string altBaslik, out VisualElement bas, params string[] siniflar)
        {
            var kart = U.El(ust, "modal-kart", "masa-kart");
            foreach (var s in siniflar) if (!string.IsNullOrEmpty(s)) kart.AddToClassList(s);
            bas = U.Gecirgen(kart, "masa-bas");
            U.Zemin(bas, U.A(UITheme.Accent, 0.16f));
            U.Zemin(U.Gecirgen(bas, "olay-serit"), UITheme.Accent);
            // HUD v2 (u113): başlıkta 3B simge (şerit gizli, HudV2.uss)
            string simge3d = kart.ClassListContains("masa-fatura") ? "fatura" : kart.ClassListContains("masa-vardiya") ? "takvim"
                           : kart.ClassListContains("masa-iflas") ? "bil_uyari" : kart.ClassListContains("masa-donusum") ? "bil_kupa" : "dikkat";
            V2Simge(bas, simge3d, "masa-3d", "v2-yalniz");
            var yazilar = U.Gecirgen(bas, "masa-bas-yazilar");
            U.Kalin(yazilar, baslik, "masa-bas-baslik");
            if (!string.IsNullOrEmpty(altBaslik)) U.Yazi(yazilar, altBaslik, "masa-bas-alt");
            return kart;
        }

        /// <summary>Düğme: üstte yazı, isteğe bağlı küçük ikinci satır. "vurgu": şirket renginde ana düğme; "uyari", "tehlike".</summary>
        Button MasaDugme(VisualElement ust, string metin, string alt, Action tik, params string[] siniflar)
        {
            var b = new Button(tik);
            b.AddToClassList("dg");
            b.AddToClassList("masa-dg");
            bool vurgu = false;
            foreach (var s in siniflar)
            {
                if (string.IsNullOrEmpty(s)) continue;
                if (s == "vurgu") vurgu = true;
                b.AddToClassList(s);
            }
            b.focusable = false;
            b.RegisterCallback<ClickEvent>(e => e.StopPropagation());
            b.text = "";
            var yazi = U.Kalin(b, metin, "masa-dg-yazi");
            Label altYazi = string.IsNullOrEmpty(alt) ? null : U.Yazi(b, alt, "masa-dg-alt");
            if (vurgu)
            {
                VurguDugme(b);
                if (!U.Krem) U.Renk(yazi, UITheme.AccentText);
                if (altYazi != null && !U.Krem) U.Renk(altYazi, U.A(UITheme.AccentText, 0.8f));
            }
            ust.Add(b);
            return b;
        }

        /// <summary>Satır: solda ad, sağda değer (döküm, kasa).</summary>
        static Label MasaSatir(VisualElement ust, string ad, string deger, Color? renk = null, bool buyuk = false)
        {
            var s = U.Gecirgen(ust, "masa-satir");
            if (buyuk) s.AddToClassList("buyuk");
            U.Yazi(s, ad, "masa-satir-ad");
            var d = U.Kalin(s, deger, "masa-satir-deger");
            if (renk.HasValue) U.Renk(d, renk.Value);
            return d;
        }

        /// <summary>Sayı karosu: simge ve etiket, altında büyük değer, isteğe bağlı küçük not.</summary>
        static VisualElement MasaKaro(VisualElement ust, Icons.Kind simge, string etiket, string deger, string alt, Color? renk = null)
        {
            var k = U.Gecirgen(ust, "masa-karo");
            if (ust.childCount == 1) k.AddToClassList("ilk");
            var us = U.Gecirgen(k, "masa-karo-ust");
            U.Simge(us, simge, Color.white, 18f);
            U.Kalin(us, etiket, "masa-etiket");
            var d = U.Kalin(k, deger, "masa-karo-deger");
            if (renk.HasValue) U.Renk(d, renk.Value);
            if (!string.IsNullOrEmpty(alt)) U.Yazi(k, alt, "masa-karo-alt");
            return k;
        }

        /// <summary>Kasa ve tecrübe hapları (kart başlığının sağında).</summary>
        void MasaHaplar(VisualElement ust)
        {
            var k = U.Gecirgen(ust, "masa-haplar");
            var e = EconomyManager.I;
            if (e != null)
            {
                var h = U.Gecirgen(k, "masa-hap");
                U.Simge(h, Icons.Kind.Wallet, Color.white, 18f);
                U.Kalin(h, Ft(e.money), "masa-hap-yazi");
            }
            var f = Faturalar.I;
            if (f != null && Faturalar.Etkin)
            {
                var h = U.Gecirgen(k, "masa-hap");
                U.Simge(h, Icons.Kind.Star, Color.white, 18f);
                U.Kalin(h, Tecrube.Veri.puan.ToString(), "masa-hap-yazi");
                U.Yazi(h, Dil.F("+{0} bu döngü", f.BekleyenTecrube), "masa-hap-alt");
            }
        }

        /// <summary>Faturanın tek satırlık durumu (rota altındaki açıklama).</summary>
        string FaturaDurumu(Fatura x)
        {
            var f = Faturalar.I;
            if (x.kapandi) return Dil.F("{0}. {1} · ödendi ({2})", x.no, x.ad, Ft(x.tutar));
            int kalan = f.KalanGun(x);
            string gun = kalan < 0 ? Dil.F("{0} gün gecikti", -kalan) : kalan == 0 ? Dil.L("bugün son gün") : Dil.F("{0} gün kaldı", kalan);
            return $"{x.no}. {x.ad} · {Ft(x.Kalan)} · {gun}";
        }

        /// <summary>
        /// Fatura rotası: 12 fatura bir teslimat rotasının durakları gibi yan yana. Ödenenler yeşil tikli, sıradaki şirket renginde,
        /// gecikmiş kırmızı, henüz gelmeyenler soluk; son durak bayrak (özgürlük). Durağın üstüne gelince alttaki satır o faturayı
        /// anlatır. tik doluysa duraklar tıklanır ve başlıkta önceki / sonraki okları çıkar (elle açılan fatura kartında).
        /// </summary>
        void FaturaYolu(VisualElement ust, Fatura secili, Action<Fatura> tik)
        {
            var f = Faturalar.I;
            if (f == null || !Faturalar.Etkin) return;
            var kap = U.Gecirgen(ust, "masa-kutu", "yol");
            var bas = U.Gecirgen(kap, "yol-bas");
            U.Kalin(bas, Dil.L("FATURA ROTASI"), "masa-etiket");
            U.Yazi(bas, Dil.F("{0} / {1} durak geçildi", f.BorcOdenen, Faturalar.SonFatura), "yol-sayac");
            if (tik != null)
            {
                int i = f.Liste.IndexOf(secili);
                Fatura onceki = i > 0 ? f.Liste[i - 1] : null;
                Fatura sonraki = i >= 0 && i < f.Liste.Count - 1 ? f.Liste[i + 1] : null;
                U.Dugme(bas, "◀", () => { if (onceki != null) tik(onceki); }, "kucuk-dg", "yol-ok").SetEnabled(onceki != null);
                U.Dugme(bas, "▶", () => { if (sonraki != null) tik(sonraki); }, "kucuk-dg", "yol-ok").SetEnabled(sonraki != null);
            }

            string varsayilan = f.Ozgur ? Dil.L("Kuruluş borcu bitti: artık haftalık işletme faturası ve aylık vergi geliyor.")
                              : secili != null ? FaturaDurumu(secili)
                              : Dil.L("Açık fatura yok; sıradaki fatura yolda.");
            var alt = U.Yazi(null, varsayilan, "yol-alt");
            if (f.Ozgur) alt.AddToClassList("iyi");

            var sozluk = new Dictionary<int, Fatura>();
            foreach (var x in f.Liste) sozluk[x.no] = x;
            var siradaki = f.Siradaki;
            var sira = U.Gecirgen(kap, "yol-sira");
            bool oncekiOdendi = false;
            for (int no = 1; no <= Faturalar.SonFatura; no++)
            {
                if (no > 1)
                {
                    var bag = U.Gecirgen(sira, "yol-bag");
                    if (oncekiOdendi) bag.AddToClassList("dolu");
                }
                var d = U.El(sira, "yol-durak");
                string ipucu;
                oncekiOdendi = false;
                if (!sozluk.TryGetValue(no, out var x))
                {
                    d.AddToClassList("kilitli");
                    if (no == Faturalar.SonFatura) U.Simge(d, Icons.Kind.Flag, U.A(Color.white, 0.55f), 14f);
                    else U.Kalin(d, no.ToString(), "yol-no");
                    ipucu = no == Faturalar.SonFatura ? Dil.F("{0}. durak · son kuruluş faturası: ödenince borç biter", no) : Dil.F("{0}. durak · henüz gelmedi", no);
                }
                else
                {
                    int kalan = f.KalanGun(x);
                    var noYazi = U.Kalin(d, x.kapandi ? "✓" : no.ToString(), "yol-no");
                    if (x.kapandi) { d.AddToClassList("odendi"); oncekiOdendi = true; }
                    else if (kalan < 0) d.AddToClassList("gecikti");
                    else
                    {
                        d.AddToClassList("acik");
                        if (x == siradaki)
                        {
                            d.AddToClassList("siradaki");
                            U.Zemin(d, UITheme.Accent);
                            U.Renk(noYazi, UITheme.AccentText);
                        }
                    }
                    if (x == secili)
                    {
                        d.AddToClassList("secili");
                        U.Gecirgen(d, "yol-isaret");
                    }
                    ipucu = FaturaDurumu(x);
                    if (tik != null)
                    {
                        var xx = x;
                        U.Tikla(d, () => tik(xx));
                        d.AddToClassList("tiklanir");
                    }
                }
                string ip = ipucu;
                d.RegisterCallback<PointerEnterEvent>(_ => U.Metin(alt, ip));
                d.RegisterCallback<PointerLeaveEvent>(_ => U.Metin(alt, varsayilan));
            }
            kap.Add(alt);
        }

        // ------------------------------------------------------------------ gün sonu (vardiya raporu)

        void GunSonuKur(GameEvent ev)
        {
            var v = ev.veri as GunSonuVerisi;
            if (v == null) throw new InvalidOperationException("gün sonu verisi yok");
            var f = Faturalar.I;
            bool fat = f != null && Faturalar.Etkin;
            bool iyi = v.net >= 0;

            var sahne = U.Gecirgen(masaPerde, "masa-sahne");
            var kart = MasaKart(sahne, Dil.L("Vardiya raporu"), v.tarih, out var bas, "masa-vardiya");
            U.Cip(bas, iyi ? Dil.L("Kârlı gün") : Dil.L("Zararlı gün"), iyi ? U.Iyi : U.Kotu);
            MasaHaplar(bas);

            var govde = U.Gecirgen(kart, "masa-govde");

            // Üst sıra: sayı karoları
            var karolar = U.Gecirgen(govde, "masa-karolar");
            MasaKaro(karolar, Icons.Kind.Orders, Dil.L("TESLİMAT"), v.teslimat.ToString(), "paket");
            Color iptalRenk = v.iptalOrani > 0.05f ? U.Kotu : v.iptalOrani > 0.02f ? U.Uyari : U.Iyi;
            MasaKaro(karolar, Icons.Kind.Frown, Dil.L("İPTAL"), v.iptal.ToString(),
                     v.iptal > 0 ? Dil.F("siparişlerin %{0:0}'i", v.iptalOrani * 100f) : Dil.L("iptal yok"), iptalRenk);
            if (v.itibarVar)
            {
                string ok = v.itibarDegisim > 0.005f ? " ▲" : v.itibarDegisim < -0.005f ? " ▼" : "";
                Color ir = v.itibarDegisim < -0.02f ? U.Kotu : v.itibarDegisim > 0.02f ? U.Iyi : U.YaziRengi;
                MasaKaro(karolar, Icons.Kind.Star, Dil.L("İTİBAR"), $"{v.itibar:0.00}{ok}",
                         Dil.L("dünden ") + (v.itibarDegisim >= 0f ? "+" : "−") + Mathf.Abs(v.itibarDegisim).ToString("0.00"), ir);
            }
            bool kuryeVar = !string.IsNullOrEmpty(v.gununKuryesi);
            MasaKaro(karolar, Icons.Kind.Couriers, Dil.L("GÜNÜN KURYESİ"), kuryeVar ? v.gununKuryesi : "—",
                     kuryeVar ? Dil.F("{0} paket", v.gununKuryesiPaket) : Dil.L("Bugün teslimat yok")).AddToClassList("genis");

            // Orta: kazanç dökümü ve kasa
            var ikili = U.Gecirgen(govde, "masa-ikili");
            var dokum = U.Gecirgen(ikili, "masa-kutu", "esnek");
            U.Kalin(dokum, Dil.L("KAZANÇ DÖKÜMÜ"), "masa-etiket");
            MasaSatir(dokum, Dil.L("Gelir"), Ft(v.gelir));
            var cipler = U.Gecirgen(dokum, "masa-cipler");
            MasaCip(cipler, Icons.Kind.Shops, Dil.L("komisyon"), v.komisyon);
            MasaCip(cipler, Icons.Kind.Orders, Dil.L("teslimat ücreti"), v.ucret);
            if (v.digerGelir > 0) MasaCip(cipler, Icons.Kind.Coins, Dil.L("diğer"), v.digerGelir);
            MasaSatir(dokum, Dil.L("Gider"), (v.gider > 0 ? "−" : "") + Ft(v.gider));
            if (v.kuryeHakedis > 0) U.Yazi(dokum, Dil.F("bunun {0}'ı kurye hakedişi", Ft(v.kuryeHakedis)), "masa-not");
            U.Gecirgen(dokum, "masa-ayrac");
            MasaSatir(dokum, Dil.L("Net kâr"), (iyi ? "+" : "−") + Ft(Math.Abs(v.net)), iyi ? U.Iyi : U.Kotu, true);

            var kasa = U.Gecirgen(ikili, "masa-kutu", "dar");
            U.Kalin(kasa, Dil.L("KASA"), "masa-etiket");
            U.Kalin(kasa, Ft(v.kasa), "masa-kasa");
            if (v.kasaDegisimVar)
                U.Renk(U.Yazi(kasa, Dil.L("dünden ") + (v.kasaDegisim >= 0 ? "+" : "−") + Ft(Math.Abs(v.kasaDegisim)), "masa-kasa-alt"),
                       v.kasaDegisim >= 0 ? U.Iyi : U.Kotu);
            U.Gecirgen(kasa, "esnek");
            U.Gecirgen(kasa, "masa-ayrac");
            MasaSatir(kasa, Dil.L("Harcanabilir"), Ft(v.serbest), v.serbest < 0 ? U.Kotu : (Color?)null);

            // Fatura rotası
            if (fat) FaturaYolu(govde, f.Siradaki, null);

            // Ayrıntılı rapor (eski kartın metni)
            if (gunSonuAyrinti)
            {
                var kay = new ScrollView(ScrollViewMode.Vertical);
                kay.AddToClassList("kaydir");
                kay.AddToClassList("masa-rapor");
                kay.horizontalScrollerVisibility = ScrollerVisibility.Hidden;
                govde.Add(kay);
                var t = U.Yazi(kay, ev.body ?? "", "masa-rapor-yazi");
                t.enableRichText = true;
            }

            // Alt şerit: solda yan işler, sağda fatura ve Devam
            var alt = U.Gecirgen(kart, "masa-alt");
            MasaDugme(alt, Dil.L("Geliştirmeler"), null, () => MasaSec(0, () => SekmeyeGit(Tab.Gelistirmeler)), "ilk");
            if (fat && !f.KumarBugunOynandi)
            {
                long serbest = Math.Max(0L, EconomyManager.I.FreeCash);
                long bahis = serbest / 4 / 4000 * 4000;
                if (bahis > 0)
                    MasaDugme(alt, Dil.L("Çift ya da hiç"), Ft(bahis), () => AskConfirm(Dil.L("Çift ya da hiç"),
                        Dil.F("Harcanabilir paranın dörtte biri, {0} ortaya konacak. %{1:0} ihtimalle iki katı geri gelir, yoksa gider. Günde bir kez.", Ft(bahis), f.KumarSansi * 100f),
                        Dil.L("At"), () => f.CiftYaDaHic(bahis)));
            }
            U.Gecirgen(alt, "esnek");
            var s = fat ? f.Siradaki : null;
            if (s != null)
            {
                int g = f.KalanGun(s);
                string gy = g < 0 ? Dil.F("{0} gün gecikti", -g) : g == 0 ? Dil.L("Bugün son gün") : Dil.F("{0} gün kaldı", g);
                MasaDugme(alt, Dil.L("Fatura · ") + Ft(s.Kalan), gy, () => MasaSec(0, () => FaturaKagidiniAc(s.no)),
                          g < 0 ? "tehlike" : g <= 1 ? "uyari" : null);
            }
            MasaDugme(alt, Dil.L("Devam"), null, () => MasaSec(0), "vurgu");

            var linkler = U.Gecirgen(sahne, "masa-linkler");
            U.Tikla(U.Yazi(linkler, gunSonuAyrinti ? Dil.L("Ayrıntıları gizle ▲") : Dil.L("Ayrıntılı rapor ▼"), "masa-link"),
                    () => { if (MasaTikSerbest()) gunSonuAyrinti = !gunSonuAyrinti; });
            if (ev.choices.Count > 1)
                U.Tikla(U.Yazi(linkler, Dil.L("Gün sonu ekranını kapat (Ayarlar'dan açılır)"), "masa-link"), () => MasaSec(1));
        }

        void MasaCip(VisualElement ust, Icons.Kind k, string ad, long deger)
        {
            var c = U.Gecirgen(ust, "masa-cip");
            U.Simge(c, k, Color.white, 16f);
            U.Kalin(c, Ft(deger), "masa-cip-deger");
            U.Yazi(c, ad, "masa-cip-ad");
        }

        // ------------------------------------------------------------------ bir avantaj seç

        void KartSecKur(GameEvent ev)
        {
            var kartlar = ev.veri as List<KartGorunumu>;
            if (kartlar == null || kartlar.Count != ev.choices.Count) throw new InvalidOperationException("kart görünümleri seçeneklerle uyuşmuyor");
            MasaHaplar(U.Gecirgen(masaPerde, "masa-kose"));
            var sahne = U.Gecirgen(masaPerde, "masa-sahne");
            var bas = U.Gecirgen(sahne, "masa-secim-bas");
            var f = Faturalar.I;
            if (f != null) U.Cip(bas, Dil.F("{0}. fatura ödendi", f.OdenenSayi), U.Iyi);
            U.Kalin(bas, Dil.L("Bir avantaj seç"), "masa-secim-baslik");
            U.Yazi(bas, f != null ? Dil.L("Kalıcı avantajlar bu döngü bitene kadar sürer.") : ev.body, "masa-secim-alt");

            var sira = U.Gecirgen(sahne, "masa-secenekler");
            for (int i = 0; i < kartlar.Count; i++)
            {
                var k = kartlar[i];
                int idx = i;
                var kart = U.El(sira, "modal-kart", "masa-secenek");
                U.Tikla(kart, () => MasaSec(idx));
                U.Zemin(U.Gecirgen(kart, "masa-secenek-serit"), UITheme.Accent);
                var ic = U.Gecirgen(kart, "masa-secenek-ic");
                var sg = U.Gecirgen(ic, "masa-secenek-simge");
                U.Zemin(sg, U.A(UITheme.Accent, 0.16f));
                U.Simge(sg, (Icons.Kind)k.simge, Color.white, 56f);
                U.Kalin(ic, k.sure, "masa-sure", k.tur == 0 ? "kalici" : k.tur == 1 ? "gecici" : "anlik");
                U.Kalin(ic, k.ad, "masa-secenek-ad");
                U.Yazi(ic, k.aciklama, "masa-secenek-aciklama");
                U.Gecirgen(ic, "esnek");
                if (!string.IsNullOrEmpty(k.once))
                {
                    var kutu = U.Gecirgen(ic, "masa-degisim");
                    if (!string.IsNullOrEmpty(k.oncekiAd))
                        U.Kalin(kutu, k.oncekiAd.ToUpper(Dil.Turkce ? new System.Globalization.CultureInfo("tr-TR") : Dil.Kultur), "masa-etiket");
                    var os = U.Gecirgen(kutu, "masa-degisim-satir");
                    U.Kalin(os, k.once, "masa-degisim-once");
                    U.Kalin(os, "→", "masa-degisim-ok");
                    U.Kalin(os, k.sonra, "masa-degisim-sonra");
                }
                MasaDugme(ic, Dil.L("Seç"), null, () => MasaSec(idx), "vurgu", "masa-secenek-dg");
            }
        }

        // ------------------------------------------------------------------ fatura kartı

        Fatura SeciliFatura()
        {
            var f = Faturalar.I;
            if (f == null) return null;
            if (faturaSeciliNo > 0) foreach (var x in f.Liste) if (x.no == faturaSeciliNo) return x;
            if (f.Siradaki != null) return f.Siradaki;
            return f.Liste.Count > 0 ? f.Liste[f.Liste.Count - 1] : null;
        }

        /// <summary>Elle açılan fatura kartının üstündeki sekme şeridi: aynı menünün diğer ekranlarına geçiş.</summary>
        void MasaSekmeler(VisualElement ust)
        {
            var s = U.El(ust, "masa-sekmeler");
            void Sekme(string ad, bool secili, Action tik)
            {
                var l = U.Kalin(s, ad, "masa-sekme");
                if (secili)
                {
                    U.Zemin(l, UITheme.Accent);
                    U.Renk(l, UITheme.AccentText);
                }
                else U.Tikla(l, tik);
            }
            Sekme(Dil.L("Faturalar"), true, null);
            Sekme(Dil.L("Gelişim ağacı"), false, () => { faturaKagidiAcik = false; SekmeyeGit(Tab.Gelistirmeler); });
            Sekme(Dil.L("Finans"), false, () => { faturaKagidiAcik = false; financePage = 0; SekmeyeGit(Tab.Finans); });
            Sekme(Dil.L("Kuryeler"), false, () => { faturaKagidiAcik = false; SekmeyeGit(Tab.Kuryeler); });
        }

        /// <summary>
        /// Fatura kartı. ev doluysa olayın seçenekleri düğme olur ve olayın metni kartın sağında durur; değilse (elle) üstte
        /// sekmeler, altta Öde / Vinnie'yi ara / İflas et / Kapat.
        /// </summary>
        void FaturaKagidiKur(GameEvent ev, Fatura x)
        {
            var f = Faturalar.I;
            if (x == null || f == null) throw new InvalidOperationException("fatura yok");
            bool elle = ev == null;
            var e = EconomyManager.I;
            int kalan = f.KalanGun(x);

            var sahne = U.Gecirgen(masaPerde, "masa-sahne");
            if (elle) MasaSekmeler(sahne);
            string baslik = elle ? Dil.L("Faturalar") : string.IsNullOrEmpty(ev.title) ? Dil.L("Yeni fatura") : ev.title;
            var kart = MasaKart(sahne, baslik, elle ? Dil.L("Fatura ödenince bir avantaj seçersin") : null, out var bas,
                                "masa-fatura", elle ? null : "olayli");
            MasaHaplar(bas);

            var govde = U.Gecirgen(kart, "masa-fatura-govde");
            var sol = U.Gecirgen(govde, "masa-fatura-sol");

            // Fiş: kurum ve ad, durum; tutar ve son ödeme
            var fis = U.Gecirgen(sol, "fis");
            var fu = U.Gecirgen(fis, "fis-ust");
            var simge = U.Gecirgen(fu, "fis-simge");
            U.Zemin(simge, U.A(UITheme.Accent, 0.16f));
            U.Simge(simge, x.son ? Icons.Kind.Flag : Icons.Kind.Finance, Color.white, 26f);
            var adlar = U.Gecirgen(fu, "fis-adlar");
            U.Kalin(adlar, Faturalar.Kurum(x), "fis-kurum");
            U.Kalin(adlar, x.ad, "fis-ad");
            var durum = U.Gecirgen(fu, "fis-durum");
            if (x.kapandi) U.Cip(durum, Dil.L("Ödendi"), U.Iyi);
            else if (kalan < 0) U.Cip(durum, Dil.L("Gecikti"), U.Kotu);
            else if (x.son) U.Cip(durum, Dil.L("Son fatura"), U.Hardal);
            else if (x.buyuk) U.Cip(durum, Dil.L("Büyük fatura"), U.Uyari);
            else U.Cip(durum, Dil.L("Ödeme bekliyor"), U.Soluk);
            U.Yazi(durum, Dil.L("No ") + (1000 + (x.no * 7919 + 4275) % 9000), "fis-no");

            var rakamlar = U.Gecirgen(fis, "fis-rakamlar");
            var tk = U.Gecirgen(rakamlar, "fis-tutar-kap");
            U.Kalin(tk, x.kapandi ? Dil.L("ÖDENEN TUTAR") : Dil.L("ÖDENECEK TUTAR"), "masa-etiket");
            U.Kalin(tk, Ft(x.kapandi ? x.tutar : x.Kalan), "fis-tutar");
            var vade = U.Gecirgen(rakamlar, "fis-vade");
            U.Kalin(vade, Dil.L("SON ÖDEME"), "masa-etiket");
            var vd = U.Kalin(vade, x.kapandi ? Dil.L("Kapandı") : kalan < 0 ? Dil.F("{0} gün gecikti", -kalan) : kalan == 0 ? Dil.L("Bugün") : Dil.F("{0} gün", kalan),
                             "fis-vade-deger");
            U.Renk(vd, x.kapandi ? U.Iyi : kalan < 0 ? U.Kotu : kalan <= 1 ? U.Uyari : U.YaziRengi);
            // HUD v2: son ödeme kutusu duruma göre hafif tonlu (HudV2.uss)
            vade.AddToClassList(x.kapandi ? "tamam" : kalan < 0 ? "gecikti" : kalan <= 1 ? "yakin" : "normal");
            if (HudV2) U.Renk(vd, x.kapandi ? V2Yesil : kalan < 0 ? V2KirmiziYazi : kalan <= 1 ? (U.Toon ? U.Uyari : (Color)new Color32(176, 96, 0, 255)) : V2Murekkep);

            if (!x.kapandi && x.odenen > 0)
            {
                var cs = U.Gecirgen(fis, "fis-cubuk-satir");
                U.CubukEkle(cs, x.tutar > 0 ? x.odenen / (float)x.tutar : 0f, U.Iyi);
                U.Yazi(cs, Dil.F("toplam {0}, {1} ödendi", Ft(x.tutar), Ft(x.odenen)), "fis-cubuk-yazi");
            }
            if (!string.IsNullOrEmpty(x.aciklama)) U.Yazi(fis, x.aciklama, "fis-aciklama");
            if (!x.kapandi)
                U.Yazi(fis, Dil.L("Son gününü geçirme: tahsilatçı her gece kazancından keser, ardından haciz gelir."), "fis-not");

            // Fatura rotası (elle açıkken duraklar ve oklar faturalar arasında gezer)
            FaturaYolu(sol, x, elle ? (Action<Fatura>)(y => { faturaSeciliNo = y.no; masaIflasOnay = false; }) : null);

            var alt = U.Gecirgen(kart, "masa-alt");
            if (!elle)
            {
                if (!string.IsNullOrEmpty(ev.body))
                {
                    var sag = U.Gecirgen(govde, "masa-fatura-sag");
                    var kay = new ScrollView(ScrollViewMode.Vertical);
                    kay.AddToClassList("kaydir");
                    kay.AddToClassList("masa-fatura-metin");
                    kay.horizontalScrollerVisibility = ScrollerVisibility.Hidden;
                    sag.Add(kay);
                    var metin = U.Yazi(kay, ev.body, "masa-fatura-metin-yazi");
                    metin.enableRichText = true;
                }
                else kart.RemoveFromClassList("olayli");
                U.Gecirgen(alt, "esnek");
                // İlk seçenek (ana düğme) en sağda
                for (int c = ev.choices.Count - 1; c >= 0; c--)
                {
                    int idx = c;
                    MasaDugme(alt, ev.choices[c].label, null, () => MasaSec(idx), c == 0 ? "vurgu" : null);
                }
                return;
            }

            // Notlar: eksik para, tefeci, tahsilatçı
            var notlar = U.Gecirgen(sol, "masa-notlar");
            long eksik = x.kapandi ? 0L : x.Kalan - Math.Max(0L, e.FreeCash);
            bool tefeci = eksik > 0 && f.TefeciAcik(eksik);
            if (eksik > 0)
            {
                U.Yazi(notlar, Dil.F("Harcanabilir paran {0}: {1} eksik.", Ft(Math.Max(0L, e.FreeCash)), Ft(eksik)), "masa-not");
                if (!tefeci)
                    U.Yazi(notlar, f.TefeciBorc > 0 ? Dil.F("{0}'ye zaten {1} borcun var.", Faturalar.Tefeci, Ft(f.TefeciBorc)) :
                                   !f.TefeciMusait ? Dil.F("{0} şimdilik borç vermiyor.", Faturalar.Tefeci) : Dil.F("{0} bu kadar büyük borç vermiyor.", Faturalar.Tefeci),
                           "masa-not");
            }
            if (f.Gecikmis != null)
                U.Renk(U.Yazi(notlar, Dil.F("Tahsilatçı bu gece dünkü kârının %{0:0}'ini alacak · bu döngüde aldığı {1}", f.TahsilatciBuGece * 100f, Ft(f.TahsilatciKesilen)),
                              "masa-not"), U.Kotu);

            // Alt şerit: solda İflas et (ilk zorunlu iflastan sonra), sağda Kapat · Vinnie · Öde
            if (Tecrube.Veri.elleIflas && !f.Ozgur)
                MasaDugme(alt, masaIflasOnay ? Dil.L("Emin misin?") : Dil.L("İflas et"),
                          masaIflasOnay ? Dil.F("+{0} puan · kayıt silinir", f.BekleyenTecrube) : Dil.F("+{0} tecrübe", f.BekleyenTecrube),
                          () =>
                          {
                              if (!MasaTikSerbest()) return;
                              if (!masaIflasOnay) { masaIflasOnay = true; return; }
                              masaIflasOnay = false;
                              faturaKagidiAcik = false;
                              deferred = () => f.IflasEt(false);
                          }, "tehlike", "ilk");
            U.Gecirgen(alt, "esnek");
            MasaDugme(alt, Dil.L("Kapat"), null, () => faturaKagidiAcik = false, "ilk");
            if (tefeci)
            {
                long t = f.TefeciTeklif(eksik);
                MasaDugme(alt, Dil.F("{0}'yi ara", Faturalar.Tefeci), Dil.F("{0} borç · geri {1}", Ft(t), Ft(f.TefeciGeriOdeme(t))), () => AskConfirm(Dil.L("Tefeciden borç"),
                    Dil.F("{0} {1} verir; geri ödemen {2}. Ödeyene kadar her gece dünkü kârının ", Faturalar.Tefeci, Ft(t), Ft(f.TefeciGeriOdeme(t))) +
                    Dil.L("%5–10'unu payı olarak alır (borçtan düşmez); iki haftayı geçerse payı ikiye katlanır."),
                    Dil.L("Al"), () => f.TefecidenAl(t)));
            }
            if (!x.kapandi)
            {
                var ode = MasaDugme(alt, Dil.L("Öde"), Ft(x.Kalan), () => { f.Ode(x); masaIflasOnay = false; }, "vurgu");
                ode.SetEnabled(e.FreeCash >= x.Kalan);
            }
        }

        // ------------------------------------------------------------------ dönüşüm (iflas)

        void DonusumKur(GameEvent ev)
        {
            var d = ev.veri as long[];
            if (d == null || d.Length < 5) throw new InvalidOperationException("dönüşüm verisi yok");
            long sayi = d[0], odenen = d[1], puan = d[2], toplam = d[3], dongu = d[4];
            var sahne = U.Gecirgen(masaPerde, "masa-sahne");
            var kart = MasaKart(sahne, Dil.L("Döngü kapandı"), Dil.F("{0}. döngü başlıyor", dongu), out var bas, "masa-donusum");
            var h = U.Gecirgen(U.Gecirgen(bas, "masa-haplar"), "masa-hap");
            U.Simge(h, Icons.Kind.Star, Color.white, 18f);
            U.Kalin(h, toplam.ToString(), "masa-hap-yazi");
            U.Yazi(h, Dil.L("toplam puan"), "masa-hap-alt");

            var govde = U.Gecirgen(kart, "masa-govde");
            var karolar = U.Gecirgen(govde, "masa-karolar");
            MasaKaro(karolar, Icons.Kind.Finance, Dil.L("ÖDENEN FATURA"), sayi.ToString(), Dil.L("bu döngüde"));
            MasaKaro(karolar, Icons.Kind.Coins, Dil.L("TOPLAM ÖDEME"), Ft(odenen), Dil.L("her 50 € = 1 puan"));
            MasaKaro(karolar, Icons.Kind.Star, Dil.L("KAZANILAN TECRÜBE"), "+" + puan, Dil.L("kalıcı puan"), puan > 0 ? U.Hardal : (Color?)null);
            U.Kalin(govde, sayi > 0
                ? Dil.F("{0} fatura ödedin, toplam {1}. Bu {2} tecrübe puanı eder.", sayi, Ft(odenen), puan)
                : Dil.L("Hiç fatura ödemeden battın: bu döngüden tecrübe puanı yok. Bir sonrakinde ilk faturayı hemen öde."), "masa-donusum-yazi");
            U.Yazi(govde, Dil.L("Puanları kurulum ekranındaki rozet panosunda harca; yeni şirket daha güçlü başlar."), "masa-donusum-alt");

            var alt = U.Gecirgen(kart, "masa-alt");
            U.Gecirgen(alt, "esnek");
            for (int c = ev.choices.Count - 1; c >= 0; c--)
            {
                int idx = c;
                MasaDugme(alt, ev.choices[c].label, null, () => MasaSec(idx), c == 0 ? "vurgu" : null);
            }
        }

        /// <summary>
        /// u133 iflas akışının 1. ve 2. adımı (IflasAkisi). Sayfa 0: özet (dayanılan gün, faturalar tek tek, tecrübeye dönüşüm,
        /// neden). Sayfa 1: ne kalır, ne gider; "Yeni şirkete geç" kurulum ekranına rozet panosuyla gider (ana menü atlanır).
        /// </summary>
        void IflasKur(GameEvent ev)
        {
            var o = ev.veri as IflasAkisi.Ozet;
            if (o == null) throw new InvalidOperationException("iflas özeti yok");
            if (iflasSayfaOlay != ev) { iflasSayfaOlay = ev; iflasSayfa = 0; }
            var sahne = U.Gecirgen(masaPerde, "masa-sahne");

            if (iflasSayfa == 0)
            {
                var kart = MasaKart(sahne, Dil.F("{0} battı", o.sirket), o.klasik ? Dil.F("{0}. gün · {1}. döngü bitti", o.gun, o.dongu - 1) : Dil.F("{0}. gün dayandın", o.gun), out var bas, "masa-donusum", "masa-iflas");
                var h = U.Gecirgen(U.Gecirgen(bas, "masa-haplar"), "masa-hap");
                U.Simge(h, Icons.Kind.Star, Color.white, 18f);
                U.Kalin(h, "+" + o.puan, "masa-hap-yazi");
                U.Yazi(h, Dil.L("tecrübe"), "masa-hap-alt");

                var govde = U.Gecirgen(kart, "masa-govde");
                var karolar = U.Gecirgen(govde, "masa-karolar");
                MasaKaro(karolar, Icons.Kind.Clock, Dil.L("DAYANDIĞIN"), Dil.F("{0} gün", o.gun), o.oncekiEnIyi > 0 && o.odenenSayi > o.oncekiEnIyi ? Dil.L("yeni rekor!") : Dil.L("bu döngüde"));
                MasaKaro(karolar, Icons.Kind.Finance, Dil.L("ÖDENEN FATURA"), o.odenenSayi.ToString(), Ft(o.odenen));
                MasaKaro(karolar, Icons.Kind.Star, Dil.L("KAZANILAN TECRÜBE"), "+" + o.puan,
                         o.hedefPuan > 0 ? Dil.F("faturalardan {0} + hedeflerden {1}", o.puan - o.hedefPuan, o.hedefPuan) : Dil.L("her 50 € = 1 puan"),
                         o.puan > 0 ? U.Hardal : (Color?)null);

                if (o.faturalar.Count > 0)
                {
                    var liste = U.Gecirgen(govde, "masa-kutu");
                    U.Kalin(liste, Dil.L("FATURALAR"), "masa-etiket");
                    int bas0 = Math.Max(0, o.faturalar.Count - 8);   // en çok son 8 fatura
                    if (bas0 > 0) U.Yazi(liste, Dil.F("… önceki {0} fatura", bas0), "masa-not");
                    for (int i = bas0; i < o.faturalar.Count; i++)
                    {
                        var x = o.faturalar[i];
                        MasaSatir(liste, x.ad, x.odendi ? Dil.F("{0} · ödendi", Ft(x.tutar)) : Dil.F("{0} · ödenemedi", Ft(x.tutar)),   // ✓/✗ yazı tipinde yok
                                  x.odendi ? (Color?)null : U.Kotu);
                    }
                }
                U.Renk(U.Kalin(govde, Dil.L("Neden battın: ") + o.neden, "masa-donusum-yazi"), U.Kotu);
                U.Yazi(govde, o.puan > 0
                    ? Dil.F("Faturalara ödediğin her 50 € kalıcı 1 tecrübe puanı oldu. Toplam harcanabilir puanın: {0}.", o.toplamPuan)
                    : o.odenenSayi > 0 ? Dil.F("Ödediğin {0} tecrübe puanına yetmedi (her 50 € = 1 puan). Bir sonrakinde daha çok fatura öde.", Ft(o.odenen))
                    : Dil.L("Bu döngüde fatura ödenmediği için tecrübe puanı yok. Bir sonrakinde ilk faturayı hemen öde."), "masa-donusum-alt");

                var alt = U.Gecirgen(kart, "masa-alt");
                U.Gecirgen(alt, "esnek");
                MasaDugme(alt, Dil.L("Devam"), Dil.L("ne kalır, ne gider"), () => { if (MasaTikSerbest()) iflasSayfa = 1; }, "vurgu");
                return;
            }

            var kart2 = MasaKart(sahne, Dil.L("Ne kalır, ne gider"), o.klasik ? Dil.F("{0}. döngü başlıyor", o.dongu) : Dil.L("yeni şirket"), out var bas2, "masa-donusum");
            var h2 = U.Gecirgen(U.Gecirgen(bas2, "masa-haplar"), "masa-hap");
            U.Simge(h2, Icons.Kind.Star, Color.white, 18f);
            U.Kalin(h2, o.toplamPuan.ToString(), "masa-hap-yazi");
            U.Yazi(h2, Dil.L("harcanabilir puan"), "masa-hap-alt");

            var g2 = U.Gecirgen(kart2, "masa-govde");
            var ikili = U.Gecirgen(g2, "masa-ikili");
            var kalir = U.Gecirgen(ikili, "masa-kutu", "esnek");
            U.Renk(U.Kalin(kalir, Dil.L("KALIR"), "masa-etiket"), U.Iyi);
            var tv = Tecrube.Veri;
            int rozet = 0; foreach (var r in tv.rozet) if (r) rozet++;
            int perk = 0; foreach (var lv in Marka.Veri.seviye) perk += lv;
            MasaSatir(kalir, Dil.L("Tecrübe puanı"), Dil.F("{0} puan", o.toplamPuan));
            MasaSatir(kalir, Dil.L("Rozetler"), $"{rozet} / {Tecrube.RozetAdlari.Length}");
            MasaSatir(kalir, Dil.L("Marka geliştirmeleri"), Dil.F("{0} seviye", perk));
            MasaSatir(kalir, Dil.L("En iyi döngü"), tv.enIleriFatura > 0 ? Dil.F("{0} fatura", tv.enIleriFatura) : "—");
            MasaSatir(kalir, Dil.L("Şirket adı ve renkleri"), Dil.L("istersen aynı"));

            var gider = U.Gecirgen(ikili, "masa-kutu", "esnek");
            U.Renk(U.Kalin(gider, Dil.L("SIFIRLANIR"), "masa-etiket"), U.Kotu);
            MasaSatir(gider, Dil.L("Kasa"), Ft(o.kasa), o.kasa < 0 ? U.Kotu : (Color?)null);
            MasaSatir(gider, Dil.L("Kuryeler"), o.kurye.ToString());
            MasaSatir(gider, Dil.L("Dükkân sözleşmeleri"), o.dukkan.ToString());
            MasaSatir(gider, Dil.L("Açık bölgeler"), o.bolge.ToString());
            MasaSatir(gider, Dil.L("Geliştirmeler, gelişim ağacı"), Dil.L("sıfır"));
            MasaSatir(gider, Dil.L("Faturalar"), Dil.L("1. faturadan"));

            U.Yazi(g2, o.klasik && o.toplamPuan > 0
                ? Dil.L("Sırada tecrübe panosu: puanlarını rozetlere ve marka geliştirmelerine harca, sonra yeni şirketi tek tıkla kur.")
                : Dil.L("Sırada yeni şirket: aynı ad ve renklerle tek tıkla kurabilirsin."), "masa-donusum-alt");

            var alt2 = U.Gecirgen(kart2, "masa-alt");
            MasaDugme(alt2, Dil.L("← Geri"), null, () => { if (MasaTikSerbest()) iflasSayfa = 0; }, "ilk");
            U.Gecirgen(alt2, "esnek");
            if (o.klasik && o.toplamPuan > 0)
                MasaDugme(alt2, Dil.L("Tecrübe panosuna geç"), Dil.L("ana menüye dönmeden"), () => MasaSec(0), "vurgu");
            else
            {
                // u154: puan yokken pano atlanır; "Hemen başla" aynı ad, renk ve ayarlarla tek tıkla yeni şirket (eskiden kurulum
                // ekranında bir kez daha "Şirketi Kur" gerekiyordu)
                MasaDugme(alt2, Dil.L("Adı ve rengi değiştir"), Dil.L("kurulum ekranı"), () => MasaSec(0));
                MasaDugme(alt2, Dil.L("Hemen başla"), Dil.F("{0} · aynı ayarlar", o.sirket), () => { IflasAkisi.HemenBasla = true; MasaSec(0); }, "vurgu");
            }
        }
    }
}
