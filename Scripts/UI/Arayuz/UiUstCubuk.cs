using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Üst çubuk ve sağ üstteki durum sütunu (UI Toolkit).
    ///
    /// Üst çubuk (Anno / Two Point Hospital gibi): logo ve şirket adı · kısa göstergeler (simge, büyük değer, altında küçük açıklama):
    /// kasa (altında harcanabilir), itibar, çevrimiçi kurye, pazar payı · sağda tarih/saat/hava ve hız düğmeleri bir arada.
    /// Hiçbir yazı kesilmez: yer yetmezse önce şirket adı, sonra pazar payı gizlenir.
    ///
    /// Durum sütunu (RimWorld'ün sağ üstteki uyarıları gibi): süren durumlar tek tek kart olarak, tam metinle: uygulama çöktü,
    /// vergi borcu, krizler, fiyat savaşı, boost, kredi taksiti, şehir etkinliği, gece hızı. Tıklayınca ilgili pencere açılır.
    /// Eskiden bunlar üst çubukta hap olarak duruyordu ve sığmayınca yarım görünüyordu.
    /// </summary>
    public partial class GameUI
    {
        VisualElement ustKok, ustMarka, ustLogo, ustOynat, ustOynatSimge, ustHiz;
        Label ustAd, hizEk, ustOynatYazi;
        readonly List<(Label l, float hiz)> hizDilimleri = new List<(Label, float)>();

        class Gosterge
        {
            public VisualElement kok, simgeKutu, simge;
            public Label deger, alt;
            public Func<string> ipucu;   // HUD v2 durum paneli aynı açıklamayı kullanır
        }

        Gosterge gKasa, gKar, gItibar, gKurye, gPazar, gSeri, gZaman;

        static readonly Color KasaRengi = new Color(0.40f, 0.85f, 0.55f);
        static readonly Color HarcaRengi = new Color(0.45f, 0.75f, 1f);
        static readonly Color ItibarRengi = new Color(1f, 0.80f, 0.25f);
        static readonly Color Turuncu = new Color(1f, 0.62f, 0.20f);
        static readonly Color BilgiRengi = new Color(0.40f, 0.70f, 1f);

        void UiUstKur()
        {
            ustKok = U.El(katHud, "ust");
            var marka = ustMarka = U.Gecirgen(ustKok, "marka");   // logo + şirket adı tek kapsülde
            ustLogo = UiArma.Kur(marka, "logo");   // şirketin arması (simge ya da baş harf, desen; UiArma.cs)
            ustAd = U.Kalin(marka, "", "sirket-adi");

            var sol = U.Gecirgen(ustKok, "ust-gostergeler");
            gKasa = GostergeEkle(sol, Icons.Kind.Wallet, KasaRengi, () =>
            {
                var e = EconomyManager.I;
                if (e == null) return "";
                return Dil.F("Kasa: {0}. Şirketin bütün parası.\n", Ft(e.money)) +
                       Dil.F("Harcanabilir: {0}. Kuryelere ödenecek hakedişler düşülünce kalan; harcamalarını buna göre yap.\n", Ft(e.FreeCash)) +
                       Dil.L("Kurye hakedişleri ayın 15'inde ve son günü kasadan ödenir.");
            });
            gKar = GostergeEkle(sol, Icons.Kind.Chart, KasaRengi, () =>
            {
                long ort = Buyume.OrtalamaNet(7);
                float eg = Buyume.Egilim;
                return Dil.F("Son 7 günün ortalama net kârı: {0}/gün", Ft(ort)) +
                       (Mathf.Abs(eg) > 0.05f ? Dil.F(" (son 3 gün {0}, %{1:0})", (eg > 0 ? Dil.L("yükselişte") : Dil.L("düşüşte")), Mathf.Abs(eg) * 100f) : "") + ".\n" +
                       Buyume.CarpanAciklama + Dil.L(" Her büyük kilometre taşı geliri kalıcı olarak artırır.\n") +
                       (Marka.Veri.satilan > 0 || Marka.Veri.puan > 0 ? Dil.F("Marka: {0}.\n", Marka.Ozet) : "") +
                       Dil.F("Şirketin değeri {0} (Şirket > Geliştirme: şirketi satıp yeni şehirde marka puanıyla başlayabilirsin).", Ft(Marka.SirketDegeri));
            });
            U.Tikla(gKar.kok, () => SekmeyeGit(Tab.Gelistirmeler));
            gItibar = GostergeEkle(sol, Icons.Kind.Star, ItibarRengi, () =>
            {
                float f = ItibarFarki();
                return Dil.F("İtibar {0:0.00} / 5. Son 14 günün müşteri puanı ortalaması (iptal 1 yıldız sayılır; geç teslim ", CompanyProfile.Reputation) +
                       Dil.L("en az yarım yıldız götürür; yoğunluk yüzünden vazgeçen müşterilerin dörtte biri 2 yıldız bırakır). ") +
                       Dil.F("Bugün {0}{1:0.00}. İtibar yükseldikçe sipariş artar.", (f >= 0 ? "+" : "−"), Mathf.Abs(f));
            });
            gKurye = GostergeEkle(sol, Icons.Kind.Couriers, UITheme.Accent, () =>
            {
                var cm = CourierManager.I;
                var up = UpgradeManager.I;
                if (cm == null) return "";
                return Dil.F("Şu an çevrimiçi {0} kurye, toplam {1}.", cm.OnlineCount, cm.Couriers.Count) +
                       (up != null ? Dil.F(" Kurye hesabı sınırı {0} (Şirket > Geliştirme: platform paketi).", up.CourierCap) : "");
            });
            gPazar = GostergeEkle(sol, Icons.Kind.Chart, KasaRengi, PazarIpucu);
            U.Tikla(gPazar.kok, () => SekmeyeGit(Tab.Dukkanlar));
            gSeri = GostergeEkle(sol, Icons.Kind.Bolt, MapFx.Altin, () =>
            {
                var k = Kutlama.I;
                return k == null ? "" : Dil.F("Seri: art arda {0} zamanında teslimat (şirket rekoru {1}). Geç teslimat ya da iptal seriyi bozar. ", k.seri, k.enIyiSeri) +
                                        Dil.F("Rekor gün sayısı {0}, en kârlı gün {1}.", k.rekorSayisi, Ft(k.rekorNet));
            });

            U.Gecirgen(ustKok, "bosluk");

            gZaman = GostergeEkle(ustKok, Icons.Kind.Sun, Color.white, () =>
            {
                var c = GameClock.I;
                return c == null ? "" : Dil.F("{0}, {1} {2} · {3} · {4} · Yıl {5} · şirketin {6}. günü", c.DayName, c.DayOfMonth, c.MonthName, DayNight.PhaseName, c.SeasonName, c.Year, c.CompanyDay);
            });
            gZaman.kok.AddToClassList("zaman");

            var hiz = ustHiz = U.El(ustKok, "hiz");
            ustOynat = U.Tikla(U.El(hiz, "hiz-oynat"), () => { if (GameClock.I != null) GameClock.I.Paused = !GameClock.I.Paused; });
            ustOynatSimge = U.Simge(ustOynat, Icons.Kind.Pause, Color.white, 16f);
            ustOynatSimge.AddToClassList("v2-gizli");   // HUD v2: beyaz düğmede açık renkli simge okunmuyor, yerine koyu yazı
            ustOynatYazi = U.Kalin(ustOynat, "II", "hiz-oynat-yazi", "v2-yalniz");
            Ipucu(ustOynat, Dil.L("Duraklat / devam (Boşluk)"));
            foreach (float sp in new[] { 1f, 2f, 4f, 8f, 16f, 32f })
            {
                float s = sp;
                var l = U.Kalin(hiz, sp + "×", "hiz-dilim");
                U.Tikla(l, () => SetSpeed(s));
                hizDilimleri.Add((l, sp));
            }
            hizEk = U.Kalin(hiz, "", "hiz-dilim");
            Ipucu(hizEk, Dil.L("Klavyeden seçilen hız (6–8). Normal hızlar için soldakilerden birine bas."));

            DurumKur();
        }

        Gosterge GostergeEkle(VisualElement ust, Icons.Kind simge, Color renk, Func<string> ipucu)
        {
            var g = new Gosterge();
            g.kok = U.El(ust, "gosterge");
            g.simgeKutu = U.Gecirgen(g.kok, "gosterge-simge-kutu");
            g.simge = U.Simge(g.simgeKutu, simge, renk, 0f, "gosterge-simge");
            U.Zemin(g.simgeKutu, U.A(renk, 0.18f));
            var yazi = U.Gecirgen(g.kok, "gosterge-yazi");
            g.deger = U.Kalin(yazi, "", "gosterge-deger");
            g.alt = U.Yazi(yazi, "", "gosterge-alt");
            g.ipucu = ipucu;
            Ipucu(g.kok, ipucu);
            return g;
        }

        static void GostergeAyarla(Gosterge g, string deger, string alt, Color simgeRengi, Color? degerRengi = null, Color? altRengi = null, Icons.Kind? simge = null)
        {
            U.Metin(g.deger, deger);
            U.Metin(g.alt, alt);
            U.Renk(g.deger, U.Okunur(degerRengi ?? U.YaziRengi));   // koyu panelde okunur
            U.Renk(g.alt, U.Okunur(altRengi ?? U.Soluk));
            U.SimgeAyarla(g.simge, simge ?? (Icons.Kind)g.simge.userData, simgeRengi);
            U.Zemin(g.simgeKutu, U.A(simgeRengi, 0.18f));
        }

        float ItibarFarki()
        {
            var omr = OrderManager.I;
            return omr != null && omr.reputationAtDayStart >= 0f ? CompanyProfile.Reputation - omr.reputationAtDayStart : 0f;
        }

        /// <summary>Pencereyi açar (açıksa kapatmaz).</summary>
        void SekmeyeGit(Tab t)
        {
            if (panelOpen && tab == t) return;
            OpenTab(t);
        }

        string PazarIpucu()
        {
            var rv = RivalCompany.I;
            if (rv == null) return "";
            var sb = new System.Text.StringBuilder();
            sb.Append(Dil.F("Pazar payın: geçen hafta şehirdeki teslimatların %{0:0}'i sende", rv.MarketShare * 100f));
            sb.Append(rv.ShareTrend >= 0f ? Dil.F(" (+{0:0.0} puan).", rv.ShareTrend * 100f) : Dil.F(" (−{0:0.0} puan).", -rv.ShareTrend * 100f));
            foreach (var r in rv.Rakipler)
                if (!r.satinAlindi) sb.Append(Dil.F("\n{0}: %{1:0} · {2} kurye · itibar {3:0.0}", r.ad, rv.PayiOf(r) * 100f, r.couriers, r.reputation));
            sb.Append(Dil.L("\nTıkla: İşletme > Rakipler."));
            return sb.ToString();
        }

        void UiUstYenile(bool agir)
        {
            var clock = GameClock.I;
            if (clock == null) return;
            var prim = CompanyProfile.Primary;
            var sec = CompanyProfile.Secondary;

            // Hız düğmeleri her karede (tıklama hemen görünsün)
            bool paused = clock.Paused;
            bool v2 = HudV2;   // v2'de renkler HudV2.uss'ten (.acik / .durdu sınıfları); satır içi renk verilmez
            U.Sinif(ustOynat, "durdu", paused);
            if (paused && !v2) U.Zemin(ustOynat, U.Uyari); else ZeminSil(ustOynat);
            U.SimgeAyarla(ustOynatSimge, paused ? Icons.Kind.Play : Icons.Kind.Pause,
                          v2 ? (paused ? Color.white : V2Murekkep) : paused ? new Color(0.12f, 0.08f, 0.02f) : U.YaziRengi);
            if (v2) U.Metin(ustOynatYazi, paused ? "▶" : "II");
            foreach (var (l, sp) in hizDilimleri)
            {
                bool on = IsSpeed(clock, sp);
                U.Sinif(l, "acik", on);
                if (v2) { ZeminSil(l); RenkSil(l); continue; }
                if (on) U.Zemin(l, prim); else ZeminSil(l);
                U.Renk(l, on ? sec : (paused ? U.A(U.Soluk, 0.6f) : U.Soluk));
            }
            bool ek = !paused && clock.SpeedMultiplier > 32.5f;
            U.Goster(hizEk, ek);
            if (ek)
            {
                U.Metin(hizEk, clock.SpeedMultiplier.ToString("0") + "×");
                U.Sinif(hizEk, "acik", true);
                if (v2) { ZeminSil(hizEk); RenkSil(hizEk); }
                else { U.Zemin(hizEk, prim); U.Renk(hizEk, sec); }
            }

            if (!agir) return;
            var eco = EconomyManager.I;
            var weather = WeatherSystem.I;
            var cm = CourierManager.I;
            if (eco == null || weather == null || cm == null) return;

            if (ustKok.style.borderBottomColor != prim) ustKok.style.borderBottomColor = prim;
            UiArma.Boya(ustLogo, ArmaVeri.Simdiki);   // v2'de plaket şirket renginde: arma beyaz halkayla ayrılır (HudV2.uss)
            U.Metin(ustAd, CompanyProfile.Name);

            bool eksi = eco.FreeCash < 0;
            GostergeAyarla(gKasa, Ft(eco.money), Dil.F("harcanabilir {0}", Ft(eco.FreeCash)), KasaRengi, null, eksi ? U.Kotu : (Color?)null);
            long karOrt = Buyume.OrtalamaNet(7);
            float karEg = Buyume.Egilim;
            GostergeAyarla(gKar, (karOrt >= 0 ? "+" : "−") + Ft(System.Math.Abs(karOrt)) + (karEg > 0.05f ? " ▲" : karEg < -0.05f ? " ▼" : ""),
                           Dil.F("günlük kâr · ×{0:0.00}", Buyume.KomisyonCarpani), KasaRengi, karOrt < 0 ? U.Kotu : (Color?)null);
            float fark = ItibarFarki();
            GostergeAyarla(gItibar, $"{CompanyProfile.Reputation:0.0}" + (fark > 0.01f ? " ▲" : fark < -0.01f ? " ▼" : ""), Dil.L("itibar"), ItibarRengi,
                           fark < -0.01f ? new Color(1f, 0.6f, 0.5f) : (Color?)null);
            var up = UpgradeManager.I;
            bool dolu = up != null && up.CourierCapFull;
            GostergeAyarla(gKurye, $"{cm.OnlineCount} / {cm.Couriers.Count}", dolu ? Dil.L("çevrimiçi · hesaplar dolu") : Dil.L("çevrimiçi"), prim, null,
                           dolu ? Turuncu : (Color?)null);
            PazarYenile();
            GostergeAyarla(gZaman, $"{clock.Hour:00}:{clock.Minute:00}", $"{KisaGun(clock.DayName)} {clock.DayOfMonth} {KisaAy(clock.MonthName)} · {weather.Name}",
                           WeatherTint(weather.Current), null, null, WeatherIcon(weather.Current));

            // Yer yetmezse yazı kesilmez, gösterge gizlenir: önce şirket adı, sonra pazar payı
            float sw = UiEkranGenisligi;
            U.Goster(ustAd, v2 || sw >= 1320f);   // v2'de üst çubuk yok: plaket hep adıyla
            U.Goster(gPazar.kok, sw >= 1160f && RivalCompany.I != null);
            var kut = Kutlama.I;
            bool seriVar = kut != null && kut.seri >= 10 && sw >= 1240f;
            U.Goster(gSeri.kok, seriVar);
            if (seriVar) GostergeAyarla(gSeri, $"×{kut.seri}", Dil.F("seri · rekor {0}", kut.enIyiSeri), MapFx.Altin, kut.seri >= kut.enIyiSeri ? MapFx.Altin : (Color?)null);

            DurumYenile(eco);
        }

        void PazarYenile()
        {
            var rv = RivalCompany.I;
            if (rv == null) return;
            bool veriYok = rv.myDeliveriesLastWeek + rv.deliveriesLastWeek == 0;
            if (veriYok)
            {
                GostergeAyarla(gPazar, "—", Dil.F("pazar payı · {0} rakip", rv.AktifRakip), U.Soluk);
                return;
            }
            float pay = rv.MarketShare, tr = rv.ShareTrend;
            Rakip enb = null;
            foreach (var r in rv.Rakipler) if (!r.satinAlindi && (enb == null || rv.PayiOf(r) > rv.PayiOf(enb))) enb = r;
            float enbPay = enb != null ? rv.PayiOf(enb) : 0f;
            // En büyük rakibi açık ara geçtiysen yeşil, başa başsa turuncu, gerideysen kırmızı
            Color renk = pay >= enbPay * 1.15f ? KasaRengi : pay >= enbPay * 0.8f ? Turuncu : U.Kotu;
            GostergeAyarla(gPazar, $"%{pay * 100f:0}" + (tr > 0.005f ? " ▲" : tr < -0.005f ? " ▼" : ""),
                           enb != null ? Dil.F("pazar payı · {0} %{1:0}", enb.kisa, enbPay * 100f) : Dil.L("pazar payı"), renk);
        }

        static string KisaGun(string gun)
        {
            switch (gun)
            {
                case "Pazartesi": return Dil.L("Pzt");
                case "Salı": return Dil.L("Sal");
                case "Çarşamba": return Dil.L("Çar");
                case "Perşembe": return Dil.L("Per");
                case "Cuma": return Dil.L("Cum");
                case "Cumartesi": return Dil.L("Cmt");
                case "Pazar": return Dil.L("Paz");
                default: return string.IsNullOrEmpty(gun) || gun.Length <= 3 ? gun : gun.Substring(0, 3);
            }
        }
        static string KisaAy(string ay) => string.IsNullOrEmpty(ay) || ay.Length <= 4 ? ay : ay.Substring(0, 3);

        // ------------------------------------------------------------------ durum sütunu (sağ üst)

        VisualElement durumKok;
        U.Liste<string, DurumOge, DurumKart> durumlar;
        readonly List<DurumOge> durumListe = new List<DurumOge>();

        class DurumOge
        {
            public string anahtar, baslik, alt;
            public Icons.Kind simge;
            public Color renk;
            public Action tik;
        }

        class DurumKart
        {
            public VisualElement kok, serit, simgeKutu, simge, simge3d, kenar;
            public Label baslik, alt, git;
            public string ipucu;
            public Action tik;
        }

        void DurumKur()
        {
            durumKok = U.Gecirgen(katHud, "durum");
            durumlar = new U.Liste<string, DurumOge, DurumKart>(durumKok, o => o.anahtar, DurumKartKur, k => k.kok, DurumKartYenile);
        }

        DurumKart DurumKartKur(DurumOge o)
        {
            var k = new DurumKart();
            k.kok = U.El(null, "durum-kart");
            U.Tikla(k.kok, () => k.tik?.Invoke());
            k.serit = U.Gecirgen(k.kok, "durum-serit");
            k.simgeKutu = U.Gecirgen(k.kok, "durum-simge-kutu");
            k.simge = U.Simge(k.simgeKutu, o.simge, o.renk, 15f);
            k.simge3d = U.Gecirgen(k.kok, "durum-3d", "v2-yalniz");   // HUD v2: 3B simge
            k.kenar = V2Zemin(k.kok, V2YayKart).kenar;                      // HUD v2: krem zemin, kenar olayın renginde
            var yazi = U.Gecirgen(k.kok, "durum-yazi");
            k.baslik = U.Kalin(yazi, "", "durum-baslik");
            k.alt = U.Yazi(yazi, "", "durum-alt");
            if (!U.Krem) return k;
            k.git = K.Yazi(k.kok, Dil.L("Bak"), "krem-git");   // krem: kartın çözüm düğmesi (basınca kartın kendisi çalışır)
            Ipucu(k.kok, () => k.ipucu);                          // krem: açıklama kartta değil ipucunda
            return k;
        }

        void DurumKartYenile(DurumKart k, DurumOge o)
        {
            k.tik = o.tik;
            U.Zemin(k.serit, o.renk);
            U.Zemin(k.simgeKutu, U.A(o.renk, 0.2f));
            U.SimgeAyarla(k.simge, o.simge, o.renk);
            if (HudV2)
            {
                U.Zemin(k.kenar, V2Kenar(o.renk));
                V2Resim(k.simge3d, V2DurumSimgesi(o));
            }
            U.Metin(k.baslik, o.baslik);
            U.Metin(k.alt, o.alt ?? "");
            U.Goster(k.alt, !string.IsNullOrEmpty(o.alt));
            if (k.git == null) return;
            k.ipucu = string.IsNullOrEmpty(o.alt) ? o.baslik : o.baslik + "\n" + o.alt;
            int ay = o.baslik != null ? o.baslik.IndexOf(" (", StringComparison.Ordinal) : -1;
            U.Metin(k.baslik, ay > 0 ? o.baslik.Substring(0, ay) : o.baslik);   // "(en eskisi 24 dk)" ipucunda
            U.Goster(k.alt, false);
            U.Goster(k.git, o.tik != null);
            U.Sinif(k.kok, "acil", DurumOnemi(o) < 2);
        }

        int durumKullanilan;

        DurumOge DurumEkle(string anahtar, Icons.Kind simge, Color renk, string baslik, string alt, Action tik = null)
        {
            DurumOge o;
            if (durumKullanilan < durumListe.Count) o = durumListe[durumKullanilan];
            else { o = new DurumOge(); durumListe.Add(o); }
            durumKullanilan++;
            o.anahtar = anahtar; o.simge = simge; o.renk = renk; o.baslik = baslik; o.alt = alt; o.tik = tik;
            return o;
        }

        readonly List<DurumOge> durumGoster = new List<DurumOge>();

        void DurumYenile(EconomyManager eco)
        {
            durumKullanilan = 0;

            // Acil olanlar üstte
            if (CrisisManager.OrdersBlocked)
                DurumEkle("cokme", Icons.Kind.Warning, U.Kotu, Dil.L("Uygulama çöktü"), Dil.F("{0:0} dk daha sipariş gelmiyor", CrisisManager.OutageMinutesLeft));
            if (eco.taxDebt > 0)
                DurumEkle("vergi", Icons.Kind.Warning, U.Kotu, Dil.F("Vergi borcu {0}", Ft(eco.taxDebt)), Dil.L("Her gün %2 büyür · tıkla: Şirket > Para"),
                          () => { financePage = 0; SekmeyeGit(Tab.Finans); });
            if (CrisisManager.I != null)
            {
                int i = 0;
                foreach (var ce in CrisisManager.I.Effects)
                    DurumEkle("kriz" + i++, Icons.Kind.Warning, Turuncu, ce.title, Dil.F("{0} gün daha", CrisisManager.I.DaysLeft(ce)), () => SekmeyeGit(Tab.Dukkanlar));
            }
            var rv = RivalCompany.I;
            if (rv != null && rv.priceWarDays > 0 && rv.warDistrict > 0)
            {
                var wo = rv.RakipAt(rv.warOwner);
                DurumEkle("savas", Icons.Kind.Flag, U.Kotu, Dil.F("Fiyat savaşı: {0}", (wo != null ? wo.ad : "rakip")),
                          Dil.F("{0} · {1} gün · oradaki siparişler −%{2:0}", CityMap.DistrictNames[rv.warDistrict], rv.priceWarDays, (1f - rv.warFactor) * 100f),
                          () => SekmeyeGit(Tab.Dukkanlar));
            }
            if (rv != null) RakipDurumlari(rv);
            KapasiteDurumlari(eco);
            BuyumeDurumlari(eco);   // u128: elle atama, dükkân anlaşması, bölge açma

            // Para
            var loan = FamilyLoan.I;
            if (loan != null && !loan.Finished && !loan.Failed && loan.NextDue != null)
            {
                var n = loan.NextDue;
                int gun = loan.DaysUntil(n);
                Color r = gun <= 3 && eco.money < n.Remaining ? U.Kotu : gun <= 7 ? Turuncu : BilgiRengi;
                DurumEkle("kredi", Icons.Kind.Wallet, r, Dil.F("Taksit {0} · {1}", Ft(n.Remaining), n.DueText),
                          Dil.F("{0} · kalan kredi {1} · not {2}/{3}", (gun <= 0 ? Dil.L("bugün") : gun + Dil.L(" gün kaldı")), Ft(loan.Remaining), loan.Trust, loan.maxTrust),
                          () => { financePage = 0; SekmeyeGit(Tab.Finans); });
            }

            // u80: sıradaki fatura
            var fat = Faturalar.I;
            if (fat != null && Faturalar.Etkin && fat.Siradaki != null)
            {
                var fs = fat.Siradaki;
                int fg = fat.KalanGun(fs);
                Color fr = fg < 0 || (fg <= 1 && eco.FreeCash < fs.Kalan) ? U.Kotu : fg <= 2 ? Turuncu : BilgiRengi;
                DurumEkle("fatura", Icons.Kind.Wallet, fr, fg < 0 ? Dil.F("Gecikmiş fatura {0}", Ft(fs.Kalan)) : Dil.F("Fatura {0} · {1}", Ft(fs.Kalan), fs.ad),
                          Dil.F("{0} · bu döngüde {1} fatura · tecrübe +{2} · tıkla: faturayı aç", (fg < 0 ? Dil.F("{0} gün gecikti, tahsilatçı kesiyor", -fg) : fg == 0 ? Dil.L("bugün son gün") : fg + Dil.L(" gün kaldı")), fat.OdenenSayi, fat.BekleyenTecrube),
                          () => FaturaKagidiniAc());
            }

            // Fırsatlar ve bilgi
            var boost = CampaignManager.I != null ? CampaignManager.I.ActiveWindow : null;
            float wBoost = CampaignManager.I != null ? CampaignManager.I.WeatherBoostPercent : 0f;
            if (boost != null && boost.percent >= wBoost)
                DurumEkle("boost", Icons.Kind.Bolt, Turuncu, Dil.F("Boost %{0:0}", boost.percent * 100f), Dil.F("{0} · kuryeler daha çok çevrimiçi olur", boost.TimeText),
                          () => SekmeyeGit(Tab.Kampanyalar));
            else if (wBoost > 0f)
                DurumEkle("boost", Icons.Kind.Bolt, Turuncu, Dil.F("Hava boostu %{0:0}", wBoost * 100f), Dil.L("Kötü havada kuryelere ek ücret"),
                          () => SekmeyeGit(Tab.Kampanyalar));
            var ce2 = CityEvents.I != null ? CityEvents.I.ActiveNow : null;
            if (ce2 != null)
            {
                var etk = ce2;
                DurumEkle("sehir", Icons.Kind.Calendar, BilgiRengi, etk.title, etk.TimeText + (etk.HasSpot ? Dil.L(" · tıkla: haritada göster") : ""),
                          etk.HasSpot ? (Action)(() => { if (MapCamera.I != null) MapCamera.I.FocusOn(etk.Spot, 0.7f); }) : null);
            }
            if (GameClock.I.NightFastActive && !GameClock.I.Paused)
                DurumEkle("gece", Icons.Kind.Moon, new Color(0.55f, 0.6f, 1f), Dil.F("Gece hızlı · {0:0}×", GameClock.I.EffectiveSpeed), Dil.L("Gece sipariş azken zaman hızlı akar"));

            durumGoster.Clear();
            for (int i = 0; i < durumKullanilan; i++) durumGoster.Add(durumListe[i]);
            DurumlariSinirla();

            // Konum: sağ üst. Kurye telefonu ya da bina kartı (sağda) açıksa onların soluna kayar (genişlikleri farklı:
            // telefon 340, bina kartı 370); yer yoksa gizlenir. Büyük kurye kartı açıksa perdesinin altında kalır.
            float sw = UiEkranGenisligi, sh = UiEkranYuksekligi;
            float sagKart = SagKartGenisligi;
            float sag = sagKart > 0f ? sagKart : 12f;
            if (HudV2)
            {
                if (OyunKrem && kremPara != null) { KremDurumKartlari(); return; }
                // v2: üstte çubuk yok, sütun en üstten başlar; altta Dikkat kartına ya da durum paneline kadar
                bool sigarV2 = sw - sag - DurumGenislik > MapLeftGui + 12f;
                bool gorV2 = durumGoster.Count > 0 && sigarV2;
                U.Goster(durumKok, gorV2);
                if (gorV2)
                {
                    durumKok.style.right = sag;
                    float taban = sagKart > 0f ? sh - 12f : V2SagAltUst(sh);
                    durumKok.style.maxHeight = Mathf.Max(80f, taban - 14f - 10f);
                }
                durumlar.Esitle(durumGoster);
                return;
            }
            bool sigar = sw - sag - DurumGenislik > MapLeftGui + 12f;
            bool gor = durumGoster.Count > 0 && sigar;
            U.Goster(durumKok, gor);
            if (!gor) { durumlar.Esitle(durumGoster); return; }
            durumKok.style.right = sag;
            // Alttaki olaylar kartına binmesin
            float alt = olayKok != null && U.Gorunur(olayKok) && olayKok.layout.height > 1f ? olayKok.layout.height + 24f : 60f;
            durumKok.style.maxHeight = Mathf.Max(80f, sh - TopBar - 10f - alt);
            durumlar.Esitle(durumGoster);
        }

        const float DurumGenislik = 300f;

        // u171: sağ üstte en çok 3 kart; gerisi "+N daha" kartının altında (120 günlük testte 6–7 kart üst üste duruyordu).
        // Önem: kırmızı (acil) > turuncu (uyarı) > diğerleri; aynı önemde eklenme sırası korunur.
        const int DurumEnCok = 3;
        bool durumHepsi;
        DurumOge durumDaha;

        int DurumOnemi(DurumOge o) => o.renk == U.Kotu ? 0 : o.renk == Turuncu ? 1 : 2;

        void DurumlariSinirla()
        {
            if (durumGoster.Count <= DurumEnCok + 1) { durumHepsi = false; return; }   // bir fazlası için "+1 daha" kartı yer kazandırmaz
            var sirali = new List<DurumOge>(durumGoster);
            int SiraOf(DurumOge x) => durumGoster.IndexOf(x);
            sirali.Sort((a, b) => { int d = DurumOnemi(a).CompareTo(DurumOnemi(b)); return d != 0 ? d : SiraOf(a).CompareTo(SiraOf(b)); });
            int gizli = sirali.Count - DurumEnCok;
            durumGoster.Clear();
            if (durumHepsi) durumGoster.AddRange(sirali);
            else for (int i = 0; i < DurumEnCok; i++) durumGoster.Add(sirali[i]);
            if (durumDaha == null) durumDaha = new DurumOge { anahtar = "daha" };
            durumDaha.simge = Icons.Kind.Clock;
            durumDaha.renk = BilgiRengi;
            if (durumHepsi)
            {
                durumDaha.baslik = Dil.L("Daralt");
                durumDaha.alt = Dil.F("Yalnız en önemli {0} kart görünsün", DurumEnCok);
            }
            else
            {
                var adlar = new System.Text.StringBuilder();
                for (int i = DurumEnCok; i < sirali.Count && i < DurumEnCok + 3; i++) adlar.Append(adlar.Length > 0 ? " · " : "").Append(sirali[i].baslik);
                durumDaha.baslik = Dil.F("+{0} daha", gizli);
                durumDaha.alt = adlar.ToString();
            }
            durumDaha.tik = () => durumHepsi = !durumHepsi;
            durumGoster.Add(durumDaha);
        }

        /// <summary>
        /// u128 (oyuncu isteği: "dükkanlarla anlaşma kısmı görünür bir yerde değil, bulması zor; bölge açma da"):
        ///  • Elle atama dönemi: atama bekleyen sipariş varsa kart (tıkla: Siparişler).
        ///  • Sözleşmesiz, açık bölgede, serbest kasanın yettiği dükkan varsa "Yeni dükkanla anlaş" (en kârlısının adı; tıkla: Dükkanlar >
        ///    Sözleşme yok). Kuryeler yetişmiyorsa (yoğunluk) gösterilmez: yeni dükkan daha çok kaçan sipariş demek.
        ///  • Sıradaki bölgenin bedeli serbest kasaya yetiyorsa "Yeni bölge açılabilir" (tıkla: onay sorulur).
        /// </summary>
        void BuyumeDurumlari(EconomyManager eco)
        {
            var om = OrderManager.I;
            var map = CityMap.I;
            if (om == null || map == null) return;
            if (!om.autoAssign && om.Pending.Count > 0)
                DurumEkle("elle", Icons.Kind.Orders, om.Pending.Count >= 3 ? U.Kotu : Turuncu, Dil.F("{0} sipariş atama bekliyor", om.Pending.Count),
                          om.otoAtamaKilitli ? Dil.F("Elle atama: tıkla, kuryeye ver · otomatik atama: {0}", om.OtoAtamaIlerleme) : Dil.L("Otomatik atama kapalı · tıkla: Siparişler"),
                          () => SekmeyeGit(Tab.Siparisler));

            // Yalnız kuryeler gerçekten yetişmiyorsa (yoğunluk) gizli. "Hesaplar dolu, başvuran bekliyor" oyunun başında neredeyse hep
            // böyle (kurucu + 1 kurye), o yüzden kartı gizlemiyor.
            if (!om.IsBusy)
            {
                Shop en = null; int say = 0; float enDeger = -1f;
                foreach (var s in map.Shops)
                {
                    if (s.own || s.contracted || s.mutfak || s.isletme || s.kargo || !map.IsUnlocked(s.tile) || DukkanSagligi.Kapali(s)) continue;
                    if (GameClock.I.Day < s.resignBlockedUntil || s.def.contractCost > eco.FreeCash) continue;
                    say++;
                    float d = s.def.weight * (s.def.basketMin + s.def.basketMax) * s.Commission;
                    if (d > enDeger) { enDeger = d; en = s; }
                }
                if (en != null)
                {
                    var hedef = en;
                    DurumEkle("anlas", Icons.Kind.Shops, U.Iyi, say == 1 ? Dil.F("Dükkanla anlaş: {0}", en.Name) : Dil.F("{0} dükkanla anlaşabilirsin", say),
                              Dil.F("Öneri: {0} · komisyon %{1:0.#} · sözleşme {2} · tıkla: dükkan kartı", en.Name, en.Commission * 100f, Ft(en.def.contractCost)),
                              () => { DukkanKartiAc(hedef); if (MapCamera.I != null) MapCamera.I.FocusOn(hedef.tile, 0.7f); });
                }
            }

            // u132: açık rakip satış teklifi (21 gün). Para yetince tıkla: satın al.
            var rv = RivalCompany.I;
            if (rv != null && rv.SatilikAcik)
            {
                int ri = rv.satilikRakip;
                var r = rv.RakipAt(ri);
                long rb = rv.SatinAlmaBedeli(ri);
                bool yeter = eco.FreeCash >= rb;
                DurumEkle("satilik", Icons.Kind.Flag, yeter ? U.Iyi : Turuncu, Dil.F("{0} satılık · {1} gün", r.ad, rv.SatilikKalanGun),
                          yeter ? Dil.F("{0} · satın alırsan şehirden çekilir, dükkanları sana geçer · tıkla: satın al", Ft(rb))
                                : Dil.F("{0} · harcanabilir {1} · eksik {2}", Ft(rb), Ft(eco.FreeCash), Ft(rb - eco.FreeCash)),
                          yeter ? (System.Action)(() => AskConfirm(Dil.F("{0} satın al", r.ad), Dil.F("{0} {1} karşılığında satın alınsın mı? Şehirden çekilir; ", r.ad, Ft(rb)) +
                                                   Dil.F("sözleşmesiz dükkanları sana geçer. Serbest kasan: {0}.", Ft(EconomyManager.I.FreeCash)),
                                                   Dil.F("Evet, satın al ({0})", Ft(rb)), () => rv.SatinAl(ri)))
                                : null);
            }

            if (map.UnlockLevel < map.MaxLevel)
            {
                int sonraki = map.UnlockLevel + 1;
                long bedel = CityMap.BolgeBedeli(sonraki);
                if (eco.FreeCash >= bedel)
                    DurumEkle("bolge", Icons.Kind.Flag, U.Iyi, Dil.F("Yeni bölge açılabilir: {0}", CityMap.DistrictNames[sonraki]),
                              Dil.F("{0} · yeni dükkanlar ve müşteriler · harcanabilir {1} · tıkla: aç", Ft(bedel), Ft(eco.FreeCash)),
                              () => AskConfirm(Dil.L("Yeni bölge aç"), Dil.F("{0} {1} karşılığında açılsın mı? ", CityMap.DistrictNames[sonraki], Ft(bedel)) +
                                               Dil.F("Serbest kasan: {0}. Bölge açmak geri alınamaz.", Ft(EconomyManager.I.FreeCash)),
                                               Dil.F("Evet, aç ({0})", Ft(bedel)), () => map.TryUnlockNext()));
            }
        }

        /// <summary>
        /// Kuryeler yetişmiyor (yoğunluk: müşteri vazgeçiyor, itibar düşüyor, teslimat alanı daraldı) ve kurye hesapları dolu
        /// (kaç kişi bekliyor, sıradaki paket ve onun istediği bölge ne kadar). 15.11 testinde 32 kuryede 30 gün beklenirken
        /// oyuncunun ne yapacağını gösteren bir şey yoktu; binlerce sipariş sessizce kaçıyordu.
        /// </summary>
        void KapasiteDurumlari(EconomyManager eco)
        {
            var om = OrderManager.I;
            if (om != null && (om.IsBusy || om.yogunKacanToday >= 15))
            {
                int toplam = om.yogunKacanToday + EconomyManager.I.Today.deliveries;
                DurumEkle("yogun", Icons.Kind.Warning, om.IsBusy ? U.Kotu : Turuncu, Dil.L("Yoğunluk: kuryeler yetişmiyor"),
                          Dil.F("Bugün {0} müşteri vazgeçti (%{1:0}) · itibar düşüyor · ", om.yogunKacanToday, (toplam > 0 ? om.yogunKacanToday * 100f / toplam : 0f)) +
                          Dil.L("teslimat alanı daraldı · çare: kurye, boost ya da biraz daha yüksek ücret"),
                          () => SekmeyeGit(Tab.Siparisler));
            }

            var up = UpgradeManager.I;
            var ks = KayitSistemi.I;
            if (up == null || ks == null || CityMap.I == null || !up.CourierCapFull || ks.HesapBekleyen == 0) return;
            long paket = up.NextCost(UpgradeKind.Platform);
            if (paket <= 0) return;
            var pd = UpgradeManager.Def(UpgradeKind.Platform);
            int sonraki = up.Level(UpgradeKind.Platform) + 1;
            int bolge = pd.ReqDistrict(sonraki);
            var map = CityMap.I;
            string alt;
            bool bolgeLazim = bolge > 0 && map.UnlockLevel < bolge;
            if (bolgeLazim)
            {
                long bb = 0;
                for (int b = map.UnlockLevel + 1; b <= bolge; b++) bb += CityMap.BolgeBedeli(b);
                alt = Dil.F("Önce {0} bölgesi ({1}), sonra {2} paketi ({3}) · harcanabilir {4}", CityMap.DistrictNames[bolge], Ft(bb), pd.levelNames[sonraki], Ft(paket), Ft(eco.FreeCash));
            }
            else
            {
                string kilit = up.LockReason(UpgradeKind.Platform);
                alt = kilit.Length > 0 ? Dil.F("{0} paketi ({1}): {2}", pd.levelNames[sonraki], Ft(paket), kilit)
                                       : Dil.F("{0} paketi {1} ({2}) · harcanabilir {3}", pd.levelNames[sonraki], Ft(paket), pd.effect(sonraki), Ft(eco.FreeCash));
            }
            DurumEkle("hesap", Icons.Kind.Couriers, Turuncu, Dil.F("Kurye hesapları dolu · {0} kişi bekliyor", ks.HesapBekleyen), alt,
                      () => SekmeyeGit(bolgeLazim ? Tab.Dukkanlar : Tab.Gelistirmeler));
        }

        /// <summary>
        /// Rakiplerin tehdit seviyesi (pazar payına göre), önceden duyurulan hamleleri (kaç gün kaldığıyla) ve yeni yatırım alanlar.
        /// Hamleler RivalCompany.Tehditler'de (RakipTehditleri.cs).
        /// </summary>
        void RakipDurumlari(RivalCompany rv)
        {
            int sev = rv.TehditSeviyesi;
            if (sev >= 1)
                DurumEkle("tehdit", Icons.Kind.Flag, sev >= 2 ? U.Kotu : Turuncu,
                          sev >= 2 ? Dil.L("Rakipler saldırıda") : Dil.L("Rakipler tetikte"),
                          Dil.F("Pazar payın %{0:0} (eşik %{1:0}) · ", rv.MarketShare * 100f, (sev >= 2 ? rv.TehditEsigi2 : rv.TehditEsigi1) * 100f) +
                          (sev >= 2 ? Dil.L("sık hamle, yatırım, kurye ve münhasır dükkan teklifleri") : Dil.L("hamleler sıklaşır, yatırım ararlar")),
                          () => SekmeyeGit(Tab.Dukkanlar));
            int bugun = GameClock.I.Day;
            for (int i = 0; i < rv.Tehditler.Count; i++)
            {
                var t = rv.Tehditler[i];
                var r = rv.RakipAt(t.rakip);
                if (r == null || r.satinAlindi) continue;
                int kalan = t.gun - bugun;
                string ne = kalan <= 0 ? Dil.L("bu gece") : kalan == 1 ? Dil.L("yarın") : Dil.F("{0} gün içinde", kalan);
                switch (t.Tur)
                {
                    case TehditTur.Dukkan:
                        var s = rv.TehditDukkani(t);
                        if (s == null) break;
                        DurumEkle("th" + i, Icons.Kind.Shops, Turuncu, Dil.F("{0}: {1} dükkanına teklif", r.kisa, s.Name),
                                  Dil.F("{0} · memnuniyet {1:0}/100 · ", ne, s.satisfaction) +
                                  (s.exclusive ? Dil.L("münhasır ama rakipler saldırıda, bu da hedef") : Dil.L("münhasırlık önerirsen geri çekilir")),
                                  () => SekmeyeGit(Tab.Dukkanlar));
                        break;
                    case TehditTur.Kurye:
                        string adlar = t.kuryeler.Count <= 3 ? string.Join(", ", t.kuryeler)
                                     : string.Join(", ", t.kuryeler.GetRange(0, 3)) + $" +{t.kuryeler.Count - 3}";
                        DurumEkle("th" + i, Icons.Kind.Couriers, Turuncu, Dil.F("{0}: {1} kuryene teklif", r.kisa, t.kuryeler.Count),
                                  Dil.F("{0} · {1} · morali yüksek olan kalır", ne, adlar), () => SekmeyeGit(Tab.Kuryeler));
                        break;
                    case TehditTur.FiyatSavasi:
                        DurumEkle("th" + i, Icons.Kind.Flag, U.Kotu, Dil.F("{0}: fiyat savaşı hazırlığı", r.kisa),
                                  Dil.F("{0} · {1} başlıyor", CityMap.DistrictNames[Mathf.Clamp(t.bolge, 0, CityMap.DistrictNames.Length - 1)], ne),
                                  () => SekmeyeGit(Tab.Dukkanlar));
                        break;
                }
            }
            for (int i = 0; i < rv.Rakipler.Count; i++)
            {
                var r = rv.Rakipler[i];
                int gecen = bugun - r.yatirimGunu;
                if (r.satinAlindi || gecen < 0 || gecen >= 21) continue;
                DurumEkle("yatirim" + i, Icons.Kind.Coins, Turuncu, Dil.F("{0} yatırım aldı", r.ad),
                          Dil.F("{0} gün daha hızla büyüyor: kurye alıyor, hizmetini iyileştiriyor", 21 - gecen), () => SekmeyeGit(Tab.Dukkanlar));
            }
        }
    }
}
