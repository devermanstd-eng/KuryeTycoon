using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Krem arayüz: İşletme › Dükkanlar. Üstte bölge şeridi (süzer, sıradaki bölgeyi açar), solda dükkan listesi, sağda seçilinin
    /// ayrıntısı: anlaşmalı dükkan (ortaklık seviyesi, pazarlık, yalnız seninle, öncelikli mutfak), yeni dükkan (anlaş) ya da bölge
    /// (müdür, sipariş hücumu, filo merkezi). Memnuniyet, sadakat, pay gibi ayrıntılar ••• › Ayrıntı'da (UiDukkanAyrinti, bina kartıyla
    /// ortak). "Tahmini kazanç" yalnız gösterim: senin en az üç dükkanının gerçek haftalık kârından; yeterli veri yoksa görünmez.
    /// Ortak parçalar: KremBilesen.cs. Stil: Resources/UI/Arayuz/Krem/DukkanlarKrem.uss.
    /// </summary>
    public partial class GameUI
    {
        static UiSekme DukkanlarKremKur() => new DukkanlarKrem();

        /// <summary>"3. bölge" onayıyla sıradaki bölgeyi açar.</summary>
        void BolgeAcSor(Action oldu = null)
        {
            var map = CityMap.I;
            if (map == null || map.UnlockLevel >= map.MaxLevel) return;
            int sonraki = map.UnlockLevel + 1;
            long bedel = CityMap.BolgeBedeli(sonraki);
            AskConfirm(Dil.L("Yeni bölge aç"),
                Dil.F("{0} {1} karşılığında açılsın mı? ", CityMap.DistrictNames[sonraki], Ft(bedel)) +
                Dil.F("Serbest kasan: {0}. Bölge açmak geri alınamaz.", Ft(EconomyManager.I.FreeCash)),
                Dil.F("Evet, aç ({0})", Ft(bedel)), () => { map.TryUnlockNext(); oldu?.Invoke(); });
        }

        class DukkanlarKrem : KremSekmeB
        {
            int bolge;          // 0: hepsi
            int filtre;         // 0 hepsi, 1 anlaşmalı, 2 yeni
            int siralama;       // 0 kazanç, 1 sipariş, 2 memnuniyet, 3 ad
            Shop secili;
            readonly List<Shop> liste = new List<Shop>();
            readonly Dictionary<Shop, long> kar = new Dictionary<Shop, long>();   // günlük ortalama kâr (son 7 gün), listeyle yenilenir

            class BolgeKarti { public int no; public VisualElement kok, simge; public Label ad, alt; public K.AlP al; }
            readonly List<BolgeKarti> bolgeler = new List<BolgeKarti>();
            K.SecenekP filtreSec;
            K.SimgeliP siraDg;

            class DukkanSatiri { public K.SatirP s; public VisualElement simge; public Label etiket, siparis, kazanc; public K.RuhP ruh; public K.AlP al; public Shop d; }
            K.Sanal<Shop, Shop, DukkanSatiri> sanal;
            VisualElement listeKap;
            K.SayiSimgeP bos;

            VisualElement anlasmali, yeni, bolgePanel;

            // anlaşmalı
            KB.BaslikP aBas;
            K.RuhP aRuh;
            Label aSorun, seviyeAd, simdiki, sonraki, donum, kilitYazi;
            VisualElement seviyeKart, aSayilar;
            K.SecenekP miktar;
            K.CubukP seviyeCubuk;
            K.AlP seviyeAl;
            K.SayiP aSiparis, aKomisyon, aPay;
            KB.KutucukP pazarlik, yalniz, oncelik;

            // yeni
            KB.BaslikP yBas;
            K.SayiP yKomisyon, yHazirlik, ySepet;
            KB.BilgiP yTahmin, yGeri, yAgir;
            K.AlP yAl;
            Label yAlt;

            // bölge
            KB.BaslikP bBas;
            VisualElement mudurKart, adayKap;
            K.PortreP mPortre;
            Label mAd, mAlt, mMaas, mKalan, mYok;
            K.CubukP mDeneyim;
            KB.AyarP mSozlesme, mYatirim;
            K.AdimP mYuzde;
            U.Liste<BolgeMuduru, BolgeMuduru, KB.KutucukP> adaylar;
            Button adayAra;
            KB.KutucukP hucum, filo;

            protected override void Kur()
            {
                var serit = U.Gecirgen(kok, "dk-serit");
                for (int i = 1; i <= CityMap.DistrictNames.Length - 1; i++) bolgeler.Add(BolgeKartiKur(serit, i));

                var (sol, sag) = K.IkiBolme(kok);
                var ust = K.Sira(sol, "dk-ust");
                filtreSec = K.Secenek(ust, new[] { Dil.L("Hepsi"), Dil.L("Anlaşmalı"), Dil.L("Yeni") }, () => filtre, v => { filtre = v; secili = null; Hemen(); });
                K.Bosluk(ust);
                siraDg = K.SimgeliDugme(ust, "filtre", Dil.L("Kazanç"), SiraMenusu);

                var kaydir = KB.TamSatirKaydir(sol, 68f, out listeKap);
                sanal = new K.Sanal<Shop, Shop, DukkanSatiri>(kaydir, 68f, s => s, SatirKur, r => r.s.kok, SatirYaz);
                bos = K.BosDurum(sol, "isletme", Dil.L("Bu filtrede dükkan yok."));

                anlasmali = K.Kolon(sag, "dk-panel");
                yeni = K.Kolon(sag, "dk-panel");
                bolgePanel = K.Kolon(sag, "dk-panel");
                AnlasmaliKur(anlasmali);
                YeniKur(yeni);
                BolgeKur(bolgePanel);
            }

            public override ScrollView AnaKaydir => sanal.kaydir;

            public override void Acildi()
            {
                base.Acildi();
                IstekBak();
            }

            /// <summary>Eski Bölgeler sekmesini açan çağrı: müdürü olmayan ilk açık bölge.</summary>
            void IstekBak()
            {
                if (!ui.KremIstekAl(Tab.Bolgeler)) return;
                secili = null;
                bolge = 1;
                var bm = BolgeMudurleri.I;
                if (bm != null) for (int b = CityMap.I.UnlockLevel; b >= 1; b--) if (bm.MuduruOf(b) == null) bolge = b;
            }

            static bool Normal(Shop s) => !s.own && !s.kargo && !s.isletme && !s.mutfak;

            protected override void Guncelle(bool agir)
            {
                IstekBak();
                if (agir) { ListeYenile(); BolgeleriYaz(); }
                var map = CityMap.I;
                bool bp = secili == null && bolge > 0;
                U.Goster(bolgePanel, bp);
                U.Goster(anlasmali, secili != null && secili.contracted);
                U.Goster(yeni, secili != null && !secili.contracted);
                if (bp) BolgeYaz();
                else if (secili == null) return;
                else if (secili.contracted) AnlasmaliYaz(secili);
                else YeniYaz(secili);
            }

            // ================================================================== bölge şeridi

            BolgeKarti BolgeKartiKur(VisualElement ust, int no)
            {
                var b = new BolgeKarti { no = no };
                b.kok = U.Tikla(K.Kart(ust, "dk-bolge", "tiklanir"), () =>
                {
                    bolge = bolge == no && secili == null ? 0 : no;   // seçili bölgeye yeniden basmak: hepsi
                    secili = null;
                    Hemen();
                });
                b.simge = K.Simge(b.kok, "bayrak", 27f);
                var g = K.Kolon(b.kok, "kb-kutucuk-yazi");
                b.ad = K.Yazi(g, CityMap.DistrictNames[no], "k-tek");
                b.alt = K.Yazi(g, "", "k-soluk", "k-tek");
                b.al = K.Al(b.kok, () => ui.BolgeAcSor(Hemen));
                ui.Ipucu(b.kok, () => b.ad.isElided || b.alt.isElided ? b.ad.text + " · " + b.alt.text : null);
                return b;
            }

            void BolgeleriYaz()
            {
                var map = CityMap.I;
                foreach (var b in bolgeler)
                {
                    bool gor = b.no <= map.MaxLevel;
                    U.Goster(b.kok, gor);
                    if (!gor) continue;
                    bool acik = b.no <= map.UnlockLevel, sira = b.no == map.UnlockLevel + 1;
                    int top = 0, anl = 0;
                    foreach (var s in map.Shops)
                    {
                        if (s.own || CityMap.RegionOf(s.tile) != b.no) continue;
                        top++;
                        if (s.contracted) anl++;
                    }
                    U.Metin(b.alt, acik ? $"{anl} / {top}" : sira ? Dil.F("{0} yeni", top) : Dil.F("{0}. bölge", b.no));
                    K.SimgeAyarla(b.simge, acik || sira ? "bayrak" : "kilit");
                    b.kok.EnableInClassList("secili", bolge == b.no);
                    b.kok.EnableInClassList("soluk", !acik && !sira);
                    b.kok.EnableInClassList("acilir", sira);
                    U.Goster(b.al.kok, sira);
                    if (sira) b.al.Ayarla(CityMap.BolgeBedeli(b.no), EconomyManager.I.FreeCash);
                }
            }

            // ================================================================== liste

            static string SiraAdi(int i) => i == 0 ? Dil.L("Kazanç") : i == 1 ? Dil.L("Sipariş") : i == 2 ? Dil.L("Memnuniyet") : Dil.L("Ad");

            void SiraMenusu()
            {
                var l = new List<K.MenuOge>();
                for (int i = 0; i < 4; i++)
                {
                    int n = i;
                    l.Add(new K.MenuOge((n == siralama ? "✓ " : "") + SiraAdi(n), () => { siralama = n; Hemen(); }));
                }
                K.Menu(siraDg.kok, l);
            }

            void ListeYenile()
            {
                var map = CityMap.I;
                int hepsi = 0, anl = 0;
                liste.Clear();
                kar.Clear();
                foreach (var s in map.Shops)
                {
                    if (s.own) continue;
                    int b = CityMap.RegionOf(s.tile);
                    bool kilitli = !map.IsUnlocked(s.tile);
                    if (bolge > 0 ? b != bolge : kilitli) continue;   // kilitli bölgenin dükkanları yalnız o bölge seçiliyken
                    hepsi++;
                    if (s.contracted) anl++;
                    if (filtre == 1 && !s.contracted || filtre == 2 && s.contracted) continue;
                    liste.Add(s);
                    kar[s] = s.contracted ? DukkanKari.GunlukKar(s, out _) : 0L;
                }
                filtreSec.Metin(0, Dil.L("Hepsi") + " " + hepsi);
                filtreSec.Metin(1, Dil.L("Anlaşmalı") + " " + anl);
                filtreSec.Metin(2, Dil.L("Yeni") + " " + (hepsi - anl));
                filtreSec.Yenile();
                U.Metin(siraDg.yazi, SiraAdi(siralama));
                liste.Sort(Kiyasla);
                if (secili != null && !liste.Contains(secili)) secili = null;
                if (secili == null && bolge == 0 && liste.Count > 0) secili = liste[0];
                U.Goster(listeKap, liste.Count > 0);
                U.Goster(bos.kok, liste.Count == 0);
                sanal.Esitle(liste);
            }

            /// <summary>Anlaşmalılar üstte seçilen ölçüye göre; altta yeniler ucuzdan pahalıya.</summary>
            int Kiyasla(Shop a, Shop b)
            {
                if (a.contracted != b.contracted) return a.contracted ? -1 : 1;
                int s;
                if (!a.contracted && siralama != 3) s = a.def.contractCost.CompareTo(b.def.contractCost);
                else if (siralama == 0) s = kar[b].CompareTo(kar[a]);
                else if (siralama == 1) s = b.monthOrders.CompareTo(a.monthOrders);
                else if (siralama == 2) s = a.satisfaction.CompareTo(b.satisfaction);   // sorunlu olan üstte
                else s = 0;
                if (s == 0 && siralama == 0) s = b.monthOrders.CompareTo(a.monthOrders);
                return s != 0 ? s : string.Compare(a.Name, b.Name, StringComparison.CurrentCulture);
            }

            DukkanSatiri SatirKur()
            {
                var r = new DukkanSatiri();
                r.s = K.Satir(null, () => { secili = r.d; Hemen(); });
                r.simge = K.Simge(r.s.sol, "dukkan", 40f);
                r.etiket = K.Etiket(r.s.altSira, "");
                r.ruh = K.Ruh(r.s.orta, 25f);
                r.siparis = K.Yazi(r.s.orta, "", "dk-siparis");
                r.kazanc = K.Yazi(r.s.orta, "", "k-orta", "k-iyi", "dk-kazanc");
                ui.Ipucu(r.kazanc, () => Dil.L("Son 7 günün günlük ortalama kârı"));
                ui.Ipucu(r.ruh.kok, () => r.d == null ? null : Dil.F("Memnuniyet {0:0}/100", r.d.satisfaction));
                r.al = K.Al(r.s.sag, () => { secili = r.d; Anlas(r.d); Hemen(); });
                return r;
            }

            void SatirYaz(DukkanSatiri r, Shop s)
            {
                r.d = s;
                bool kilitli = !CityMap.I.IsUnlocked(s.tile);
                r.s.Secili = s == secili;
                r.s.Soluk = kilitli;
                U.Metin(r.s.ad, s.Name);
                K.SimgeRenk(r.simge, s.def.color);
                bool c = s.contracted;
                U.Goster(r.ruh.kok, c); U.Goster(r.siparis, c); U.Goster(r.kazanc, c);
                U.Goster(r.al.kok, !c);
                string etiket = null, ton = "kirmizi";
                if (c)
                {
                    U.Metin(r.s.alt, s.kargo ? Dil.L("Kargo teslimatı") : s.isletme ? Dil.L("iş ortağı") : Dil.F("%{0:0.#} komisyon", s.Commission * 100f));
                    r.ruh.Ayarla(s.satisfaction / 100f);
                    U.Metin(r.siparis, Dil.F("{0} sipariş", s.monthOrders));
                    long k = kar.TryGetValue(s, out var v) ? v : 0;
                    U.Metin(r.kazanc, k == 0 ? "–" : KB.Isaretli(k));
                    K.Ton(r.kazanc, k == 0 ? "k-soluk" : KB.ParaTonu(k));
                    if (s.satisfaction < 40f) etiket = Dil.L("Ayrılabilir");
                    else if (DukkanSagligi.Zayif(s)) etiket = DukkanSagligi.Durum(s);
                    else if (s.exclusive) { etiket = Dil.L("Yalnız senin"); ton = "yesil"; }
                    else if (s.contractEndDay - GameClock.I.Day <= 14 && Normal(s)) { etiket = Dil.F("{0} gün", Mathf.Max(0, s.contractEndDay - GameClock.I.Day)); ton = "sari"; }
                }
                else
                {
                    U.Metin(r.s.alt, Dil.F("komisyon %{0:0.#} · sepet {1}–{2}", s.Commission * 100f, Ft(s.def.basketMin), Ft(s.def.basketMax)));
                    if (s.def.kgMax >= GameData.HeavyKg && !kilitli) { etiket = Dil.L("Araba gerekir"); ton = "sari"; }
                    r.al.Ayarla(s.def.contractCost, EconomyManager.I.FreeCash, AnlasEngeli(s, true), Dil.L("Anlaş"));
                }
                K.EtiketAyarla(r.etiket, etiket, ton);
            }

            /// <summary>Anlaşma neden yapılamıyor (para hariç); boşsa yapılabilir.</summary>
            static string AnlasEngeli(Shop s, bool kisa)
            {
                if (!CityMap.I.IsUnlocked(s.tile)) return Dil.F("{0}. bölge", s.def.unlockLevel);
                if (DukkanSagligi.Kapali(s)) return kisa ? Dil.L("Kapandı") : Dil.F("Battı ve kapandı; {0} civarında yerine yeni bir işletme açılır.", GameClock.I.DateOf(s.resignBlockedUntil));
                if (GameClock.I.Day < s.resignBlockedUntil)
                    return kisa ? ShortDate(GameClock.I.DateOf(s.resignBlockedUntil)) : Dil.F("Seninle çalışmayı bıraktı; {0} tarihinden sonra yeniden teklif edebilirsin.", GameClock.I.DateOf(s.resignBlockedUntil));
                return null;
            }

            void Anlas(Shop s)
            {
                if (s == null || s.contracted || AnlasEngeli(s, true) != null) return;
                ui.ConfirmIfExpensive(s.def.contractCost, Dil.L("Sözleşme imzala"),
                    Dil.F("{0} ile {1} karşılığında sözleşme imzalansın mı? ", s.def.name, Ft(s.def.contractCost)) +
                    Dil.F("Serbest kasan: {0}.", Ft(EconomyManager.I.FreeCash)),
                    () => { CityMap.I.SignContract(s); Hemen(); });
            }

            // ================================================================== anlaşmalı dükkan

            void AnlasmaliKur(VisualElement p)
            {
                aBas = KB.Baslik(p, "dukkan", 46f);
                aRuh = K.Ruh(aBas.sag, 27f);
                ui.Ipucu(aRuh.kok, () => secili == null ? null : Dil.F("Memnuniyet {0:0}/100", secili.satisfaction));
                K.MenuDugmesi(aBas.sag, DukkanMenusu);
                ui.Ipucu(aBas.alt, () => secili == null || !Normal(secili) ? null : Dil.F("{0} · sözleşme {1} gün", DukkanSadakati.Ad(secili), Mathf.Max(0, secili.contractEndDay - GameClock.I.Day)));
                aSorun = K.Yazi(p, "", "k-kotu", "k-sar", "dk-sorun");

                aSayilar = K.Sayilar(p);
                aSayilar.AddToClassList("dk-sayilar");
                aSiparis = K.BuyukSayi(aSayilar, Dil.L("bu ay sipariş"));
                aKomisyon = K.BuyukSayi(aSayilar, Dil.L("komisyon"));
                aPay = K.BuyukSayi(aSayilar, Dil.L("payın"));

                seviyeKart = K.Kart(p, "secili", "dk-seviye");
                var b = K.Sira(seviyeKart);
                seviyeAd = K.Yazi(b, "", "k-tek", "k-esnek");
                ui.Ipucu(seviyeAd, () => DukkanSeviyesi.Aciklama);
                miktar = K.Miktar(b);
                miktar.kok.AddToClassList("dk-miktar");
                var c = K.Sira(seviyeKart, "dk-carpan");
                simdiki = K.Yazi(c, "", "k-buyuk", "k-soluk");
                K.Simge(c, "ok", 22f, "k-ara");
                sonraki = K.Yazi(c, "", "k-buyuk", "k-iyi", "k-ara");
                K.Bosluk(c);
                K.Yazi(c, Dil.L("sipariş"), "k-soluk", "k-tek");
                var d = K.Sira(seviyeKart, "dk-donum");
                seviyeCubuk = K.Cubuk(d, "k-esnek");
                donum = K.Yazi(d, "", "k-ara", "k-sabit");
                seviyeAl = K.Al(seviyeKart, SeviyeAl, true);
                kilitYazi = K.Yazi(p, "", "k-soluk", "k-sar", "dk-sorun");

                pazarlik = KB.Kutucuk(p, "grafik", () => { RivalCompany.I.Negotiate(secili); Hemen(); });
                yalniz = KB.Kutucuk(p, "kilit", YalnizMenusu);
                oncelik = KB.Kutucuk(p, "saat", OncelikSor);
                foreach (var k in new[] { pazarlik, yalniz, oncelik }) { k.alt.RemoveFromClassList("k-tek"); k.alt.AddToClassList("k-sar"); }   // uzunsa iki satır
            }

            List<K.MenuOge> DukkanMenusu()
            {
                var s = secili;
                var l = new List<K.MenuOge>();
                if (s == null) return l;
                l.Add(new K.MenuOge(Dil.L("Ayrıntı"), () => ui.KremDokum(s.Name, y => ui.UiDukkanAyrinti(y, s, RivalCompany.I))));
                l.Add(new K.MenuOge(Dil.L("Haritada göster"), () => { if (MapCamera.I != null) MapCamera.I.FocusOn(s.tile, 0.7f); ui.panelOpen = false; ui.DukkanKartiAc(s); }));
                return l;
            }

            /// <summary>Seçilen miktarda (×1, ×10, en çok) kaç seviye ve toplam bedeli. En çok: paranın yettiği kadar, en az 1.</summary>
            static int SeviyeSayisi(Shop s, out long toplam)
            {
                int n = K.miktar == 0 ? 1 : 10;
                if (K.miktar == 2) n = Mathf.Max(1, DukkanSeviyesi.AlinabilirSeviye(s, 400, EconomyManager.I.FreeCash, out _));
                return DukkanSeviyesi.AlinabilirSeviye(s, n, long.MaxValue / 2, out toplam);
            }

            void SeviyeAl()
            {
                var s = secili;
                if (s == null) return;
                int n = SeviyeSayisi(s, out _);
                for (int i = 0; i < n; i++) if (!DukkanSeviyesi.SeviyeAtla(s, n > 1)) break;
                GameSounds.Play(Sfx.Iyi);
                Hemen();
            }

            static string Sorun(Shop s)
            {
                if (s.satisfaction < 40f) return Dil.F("Memnuniyet {0:0}/100, ayrılabilir", s.satisfaction);
                if (DukkanSagligi.Zayif(s)) return Dil.F("Dükkan zor durumda: {0}", DukkanSagligi.Durum(s));
                if (s.def.hotFood && SicakYemek.DukkanOrani(s) >= SicakYemek.DukkanEsik) return SicakYemek.DukkanSatiri(s);
                return null;
            }

            void AnlasmaliYaz(Shop s)
            {
                var rv = RivalCompany.I;
                var clock = GameClock.I;
                K.SimgeRenk(aBas.simge, s.def.color);
                bool normal = Normal(s);
                aBas.Ayarla(null, s.Name, normal ? Dil.F("sözleşme {0} gün", Mathf.Max(0, s.contractEndDay - clock.Day)) : s.kargo && !s.isletme ? Dil.L("Kargo teslimatı") : Dil.L("iş ortağı"));
                aRuh.Ayarla(s.satisfaction / 100f);
                string sorun = Sorun(s);
                U.Goster(aSorun, sorun != null);
                U.Metin(aSorun, sorun);

                bool seviye = DukkanSeviyesi.Acik && DukkanSeviyesi.Uygun(s);
                U.Goster(seviyeKart, seviye);
                U.Goster(aSayilar, !seviye);
                U.Goster(kilitYazi, normal && !seviye);
                if (seviye) SeviyeYaz(s);
                else
                {
                    aSiparis.Ayarla(s.monthOrders.ToString());
                    aKomisyon.Ayarla($"%{s.Commission * 100f:0.#}");
                    aPay.Ayarla(s.exclusive || !s.rivalContracted || rv == null ? "%100" : $"%{rv.MyFraction(s) * 100f:0}");
                    if (normal) U.Metin(kilitYazi, Dil.F("Ortaklık seviyesi {0}. bölgede açılır", DukkanSeviyesi.GerekenBolge));
                }

                bool pz = normal && rv != null;
                U.Goster(pazarlik.kok, pz); U.Goster(yalniz.kok, pz); U.Goster(oncelik.kok, pz);
                if (!pz) return;
                bool bekle = clock.Day < s.negotiateCooldownUntil;
                string tarih = bekle ? Dil.F("{0} sonrası", ShortDate(clock.DateOf(s.negotiateCooldownUntil))) : null;
                bool pazarlanir = rv.CanNegotiate(s);
                pazarlik.Ayarla(Dil.L("Pazarlık"), pazarlanir ? Dil.L("komisyon +2 puan") : bekle ? tarih : Dil.L("en üst komisyon"), Dil.F("Şans %{0:0}", rv.NegotiateChance(s) * 100f), pazarlanir);
                if (s.exclusive) yalniz.Ayarla(Dil.L("Yalnız seninle"), Dil.L("+%15 sipariş"), null, true, false, "k-iyi");
                else
                {
                    bool teklif = rv.CanOfferExclusive(s);
                    yalniz.Ayarla(Dil.L("Yalnız seninle"), teklif ? Dil.L("+%15 sipariş, −3 puan") : tarih, Dil.F("Şans %{0:0}", rv.ExclusiveChance(s) * 100f), teklif);
                }
                yalniz.ipucu = Dil.L("Dükkanın müşterilerinin ne kadarı seni seçiyor: itibar, kurye sayısı ve hıza göre paylaşılır. Münhasırlık bütün rakipleri çıkarır.");
                bool degisir = Mutfak.DegistirilebilirMi(s);
                oncelik.Ayarla(Dil.L("Öncelikli mutfak"),
                    s.oncelikli ? Dil.F("açık · komisyon −{0:0} puan", Mutfak.OncelikKomisyon * 100f)
                                : Dil.F("{0:0} → {1:0} dk, −{2:0} puan", Mutfak.YogunDk(s, false), Mutfak.YogunDk(s, true), Mutfak.OncelikKomisyon * 100f),
                    s.oncelikli ? Dil.L("Bitir") : Dil.L("Anlaş"), degisir, false, s.oncelikli ? "k-iyi" : "k-soluk");
                oncelik.ipucu = degisir ? null : Dil.F("Anlaşma en sık {0} günde bir değiştirilebilir.", Mutfak.DegisimBekleme);
            }

            void SeviyeYaz(Shop s)
            {
                int lv = s.seviye, dn = DukkanSeviyesi.SonrakiDonum(lv);
                int n = SeviyeSayisi(s, out long toplam);
                miktar.Yenile();
                U.Metin(seviyeAd, Dil.F("Ortaklık Sv {0}", lv));
                U.Metin(simdiki, $"×{DukkanSeviyesi.Carpan(lv):0.00}");
                U.Metin(sonraki, $"×{DukkanSeviyesi.Carpan(lv + n):0.00}");
                int onceki = 0;
                foreach (int x in DukkanSeviyesi.Donumler) if (x <= lv) onceki = x;
                seviyeCubuk.Ayarla((lv - onceki) / (float)Mathf.Max(1, dn - onceki), K.Sari);
                U.Metin(donum, Dil.F("Sv {0}: ×{1:0.#}", dn, DukkanSeviyesi.DonumCarpani));
                seviyeAl.Ayarla(toplam, EconomyManager.I.FreeCash, null, n == 1 ? Dil.L("Seviye al") : Dil.F("{0} seviye al", n));
            }

            void YalnizMenusu()
            {
                var s = secili;
                var rv = RivalCompany.I;
                long prim = DukkanSadakati.Prim(s);
                K.Menu(yalniz.d, new List<K.MenuOge>
                {
                    new K.MenuOge(Dil.F("Teklif et (şans %{0:0})", rv.ExclusiveChance(s) * 100f), () => ui.AskConfirm(Dil.L("Münhasırlık öner"),
                        Dil.F("{0} sadece seninle çalışsın diye teklif edilsin mi? Kabul ederse bütün rakipler çıkar, siparişler %15 artar, ", s.def.name) +
                        Dil.L("komisyonun 3 puan düşer ve sözleşme 6 ay uzar. Reddederse memnuniyeti biraz düşer ve 30 gün tekrar teklif edemezsin. ") +
                        Dil.F("Kabul ihtimali yaklaşık %{0:0}.", rv.ExclusiveChance(s) * 100f),
                        Dil.L("Evet, teklif et"), () => { rv.OfferExclusive(s); Hemen(); }), rv.CanOfferExclusive(s)),
                    new K.MenuOge(Dil.F("{0} primle teklif et (şans %{1:0})", Ft(prim), rv.ExclusiveChance(s, true) * 100f), () => ui.AskConfirm(Dil.L("Primli münhasırlık"),
                        Dil.F("{0} dükkanına münhasırlık karşılığında {1} imza primi teklif edilsin mi? Prim kabul ihtimalini ", s.def.name, Ft(prim)) +
                        Dil.F("%{0:0}'den %{1:0}'e çıkarır ve sadece dükkan kabul ederse ödenir. ", rv.ExclusiveChance(s) * 100f, rv.ExclusiveChance(s, true) * 100f) +
                        Dil.L("Kabul ederse bütün rakipler çıkar, siparişler %15 artar, komisyonun 3 puan düşer ve sözleşme 6 ay uzar."),
                        Dil.L("Evet, primle teklif et"), () => { rv.OfferExclusive(s, true); Hemen(); }), rv.CanOfferExclusivePrim(s)),
                });
            }

            void OncelikSor()
            {
                var s = secili;
                ui.AskConfirm(s.oncelikli ? Dil.L("Öncelikli hazırlığı bitir") : Dil.L("Öncelikli hazırlık anlaşması"),
                    s.oncelikli
                        ? Dil.F("{0} ile öncelikli hazırlık anlaşması bitsin mi? Komisyonun {1:0} puan geri gelir ", s.def.name, Mutfak.OncelikKomisyon * 100f) +
                          Dil.L("ama siparişlerin yoğun saatte yine mutfak sırasına girer. Dükkanın memnuniyeti biraz düşer.")
                        : Dil.F("{0} senin siparişlerini sıraya sokmadan hemen hazırlasın: temel hazırlık süresi %30 kısalır ve yoğun saatte ", s.def.name) +
                          Dil.F("sıra uzamaz (yoğun saatte ~{0:0} dk yerine ~{1:0} dk). Karşılığında dükkan ", Mutfak.YogunDk(s, false), Mutfak.YogunDk(s, true)) +
                          Dil.F("komisyonundan {0:0} puan daha fazla pay alır (senin oranın %{1:0.#} → ", Mutfak.OncelikKomisyon * 100f, s.Commission * 100f) +
                          Dil.F("%{0:0.#}). Dükkan memnun olur ve rakip teklif ederse daha zor gider. ", (s.Commission - Mutfak.OncelikKomisyon) * 100f) +
                          Dil.F("Anlaşma en sık {0} günde bir değiştirilebilir.", Mutfak.DegisimBekleme),
                    s.oncelikli ? Dil.L("Evet, bitir") : Dil.L("Evet, anlaş"), () => { Mutfak.Degistir(s, !s.oncelikli); Hemen(); });
            }

            // ================================================================== yeni dükkan

            void YeniKur(VisualElement p)
            {
                yBas = KB.Baslik(p, "dukkan", 54f);
                var r = K.Sayilar(p);
                r.AddToClassList("dk-sayilar");
                yKomisyon = K.BuyukSayi(r, Dil.L("komisyon"));
                yHazirlik = K.BuyukSayi(r, Dil.L("hazırlık"));
                ySepet = K.BuyukSayi(r, Dil.L("sepet"));
                ySepet.deger.AddToClassList("dk-sepet");
                K.Cizgi(p);
                yTahmin = KB.Bilgi(p, "para", Dil.L("Tahmini kazanç"), Dil.L("Öteki dükkanlarının son 7 günlük gerçek kârına göre kaba tahmin."));
                yGeri = KB.Bilgi(p, "saat", Dil.L("Kendini çıkarır"));
                yAgir = KB.Bilgi(p, "koli", Dil.L("Ağır sipariş gelir"));
                K.Bosluk(p);
                yAl = K.Al(p, () => Anlas(secili), true);
                yAl.yazi.AddToClassList("k-tek");
                yAlt = K.Yazi(p, "", "k-soluk", "k-sar", "kb-al-alt");
            }

            void YeniYaz(Shop s)
            {
                K.SimgeRenk(yBas.simge, s.def.color);
                bool kilitli = !CityMap.I.IsUnlocked(s.tile);
                yBas.Ayarla(null, s.Name, $"{(s.def.isMarket ? Dil.L("Market") : CityMap.DistrictNames[s.def.unlockLevel])} · {ShopHours.HoursText(s.def)}");
                yKomisyon.Ayarla($"%{s.Commission * 100f:0.#}");
                yHazirlik.Ayarla(Dil.F("{0:0} dk", s.def.prepMinutes));
                ySepet.Ayarla($"{Ft(s.def.basketMin)}–{Ft(s.def.basketMax)}");
                long tahmin = kilitli ? 0 : TahminiKazanc(s);
                U.Goster(yTahmin.kok, tahmin > 0); U.Goster(yGeri.kok, tahmin > 0);
                if (tahmin > 0)
                {
                    yTahmin.Ayarla("~" + Ft(tahmin) + Dil.L("/gün"), "k-iyi");
                    yGeri.Ayarla(Dil.F("~{0} günde", Mathf.Max(1, Mathf.CeilToInt(s.def.contractCost / (float)tahmin))));
                }
                bool agir = s.def.kgMax >= GameData.HeavyKg;
                U.Goster(yAgir.kok, agir);
                if (agir) yAgir.Ayarla(Dil.L("Araba gerekir"), "k-vur");
                string engel = AnlasEngeli(s, true);
                yAl.Ayarla(s.def.contractCost, EconomyManager.I.FreeCash, engel, Dil.L("Anlaş"));
                U.Metin(yAlt, engel != null ? kilitli ? Dil.F("Kilitli: önce \"{0}\" bölgesini aç.", CityMap.DistrictNames[s.def.unlockLevel]) : AnlasEngeli(s, false)
                                            : Dil.L("bir kez ödenir") + " · " + AlimdanSonra(s.def.contractCost, out _));
            }

            /// <summary>
            /// Yeni dükkanın günlük kârı (kaba): en az üç oturmuş dükkanının (7+ gün, 10+ teslimat) gerçek kârının talep ağırlığı × sepet ×
            /// komisyona oranı. Veri azsa ya da kuryeler zaten yetişmiyorsa 0 (gösterilmez).
            /// </summary>
            static long TahminiKazanc(Shop yeni)
            {
                if (!DukkanSeviyesi.KuryeYetiyor) return 0;
                double k = 0, w = 0;
                int n = 0;
                foreach (var s in CityMap.I.Shops)
                {
                    if (!s.contracted || !Normal(s) || s.def.isMarket != yeni.def.isMarket || GameClock.I.Day - s.contractStartDay < 7) continue;
                    long g = DukkanKari.GunlukKar(s, out int adet);
                    if (adet < 10 || g <= 0) continue;
                    k += g / DukkanSeviyesi.TalepCarpani(s);
                    w += Deger(s);
                    n++;
                }
                return n >= 3 && w > 0 ? (long)(k / w * Deger(yeni)) / 400 * 400 : 0;
            }

            static double Deger(Shop s) => s.def.weight * (double)(s.def.basketMin + s.def.basketMax) * s.Commission;

            // ================================================================== bölge

            void BolgeKur(VisualElement p)
            {
                bBas = KB.Baslik(p, "bayrak", 36f);
                K.Soru(bBas.sag, () => Dil.L("Müdür bölgesindeki dükkanların siparişini artırır, memnuniyetlerini her gün yükseltir, sözleşme yenilemede rakip teklif ") +
                         Dil.L("gelince kart açmadan karar verir (mevcut şartlarla tutar ya da teklife eşitler) ve istersen yeni dükkanlarla anlaşır ") +
                         Dil.L("(kasada bedelin 3 katı varsa). Görevde kaldıkça deneyim kazanır (5 seviye). Maaşı her gün ödenir; atarken bir aylık maaş işe alım bedeli. ") +
                         Dil.L("Ayrıca bölgedeki dükkanların komisyon kartlarında senin yerine karar verir, istersen her sabah dükkan ortaklık seviyelerine yatırım yapar ") +
                         Dil.L("ve iki günde bir 2 saatlik sipariş hücumu başlatabilir. Kurye kaynaklı iade kartlarını da o karara bağlar. İki ve daha çok müdür varken gün sonu raporu kart olarak açılmaz."));
                mudurKart = K.Kart(p, "dk-mudur");
                var b = K.Sira(mudurKart);
                mPortre = K.Portre(b, 46f);
                var g = K.Kolon(b, "kb-kutucuk-yazi");
                mAd = K.Yazi(g, "", "k-orta", "k-tek");
                mAlt = K.Yazi(g, "", "k-soluk", "k-tek");
                K.MenuDugmesi(b, MudurMenusu);
                mDeneyim = K.Cubuk(mudurKart, "ince", "k-alt-ara");
                var c = K.Sira(mudurKart, "pk-cubuk-alt");
                mMaas = K.Yazi(c, "");
                mKalan = K.Yazi(c, "", "k-soluk");
                mSozlesme = KB.Ayar(mudurKart, Dil.L("Yeni dükkanla kendi anlaşsın"), () => Mudur != null && Mudur.otoSozlesme, v => { if (Mudur != null) Mudur.otoSozlesme = v; });
                mYatirim = KB.Ayar(mudurKart, Dil.L("Dükkana yatırsın"), () => Mudur != null && Mudur.otoYatirim, v => { if (Mudur != null) Mudur.otoYatirim = v; });
                mYuzde = K.Adim(mudurKart, Dil.L("her sabah kasadan en çok"), () => Mudur != null ? $"%{Mudur.yatirimYuzde}" : "",
                                d => { if (Mudur != null) Mudur.yatirimYuzde = Mathf.Clamp(Mathf.RoundToInt(Mudur.yatirimYuzde / 5f) * 5 + d * 5, 5, 60); });
                mYuzde.kok.AddToClassList("kb-adim");

                mYok = K.Yazi(p, "", "k-soluk", "k-sar", "dk-sorun");
                adayKap = K.Kolon(p, "dk-adaylar");
                adaylar = new U.Liste<BolgeMuduru, BolgeMuduru, KB.KutucukP>(adayKap, a => a, a =>
                {
                    var k = KB.Kutucuk(adayKap, "ekip", () => { if (BolgeMudurleri.I.Ata(a, bolge)) GameSounds.Play(Sfx.Iyi); Hemen(); });
                    return k;
                }, k => k.kok, AdayYaz);
                adayAra = K.Dugme(p, "", () => { BolgeMudurleri.I.AdaylariYenile(); Hemen(); }, "dk-aday-ara");
                hucum = KB.Kutucuk(p, "enerji", () => { BolgeMudurleri.I.HucumBaslat(Mudur); Hemen(); });
                filo = KB.Kutucuk(p, "kart", () => { if (FiloMerkezi.Kur(bolge)) GameSounds.Play(Sfx.Iyi); Hemen(); });
                filo.ipucu = FiloMerkezi.Aciklama;
            }

            BolgeMuduru Mudur => BolgeMudurleri.I != null && bolge > 0 ? BolgeMudurleri.I.MuduruOf(bolge) : null;

            void AdayYaz(KB.KutucukP k, BolgeMuduru a)
            {
                long bedel = BolgeMudurleri.IseAlimBedeli(a);
                k.ipucu = BolgeMudurleri.UzmanlikAciklamalari[a.uzmanlik] + "\n" + Dil.F("Maaşı {0}/ay", Ft(BolgeMudurleri.AylikMaas(a)));
                k.Ayarla(a.ad, Dil.F("{0} · yetenek %{1:0}", BolgeMudurleri.UzmanlikAdlari[a.uzmanlik], a.yetenek * 100f) + (a.gun > 0 ? Dil.L(", tecrübeli") : ""), Ft(bedel), EconomyManager.I.FreeCash >= bedel, true);
            }

            List<K.MenuOge> MudurMenusu()
            {
                var l = new List<K.MenuOge>();
                var m = Mudur;
                if (m == null) return l;
                l.Add(new K.MenuOge(Dil.L("Ayrıntı"), () => ui.KremDokum(m.ad, y => MudurDokumu(y, m))));
                l.Add(new K.MenuOge(Dil.L("Görevden al"), () => ui.AskConfirm(Dil.L("Görevden al"), Dil.F("{0} bölge müdürlüğünden ayrılacak. İşe alım bedeli geri gelmez.", m.ad),
                    Dil.L("Evet, görevden al"), () => { BolgeMudurleri.I.GorevdenAl(m); Hemen(); }), true, true));
                return l;
            }

            static void MudurDokumu(Yazici y, BolgeMuduru m)
            {
                var bm = BolgeMudurleri.I;
                y.KV(Dil.L("Uzmanlık"), BolgeMudurleri.UzmanlikAdlari[m.uzmanlik]);
                y.Kucuk(BolgeMudurleri.UzmanlikAciklamalari[m.uzmanlik]);
                y.KV(Dil.L("Etkisi"), Dil.F("sipariş +%{0:0.#} · memnuniyet +{1:0.#}/gün", BolgeMudurleri.TalepEki(m) * 100f, BolgeMudurleri.MemnuniyetArtisi(m)), U.Iyi);
                y.KV(Dil.L("Maaş"), Dil.F("{0}/ay ({1}/gün)", Ft(BolgeMudurleri.AylikMaas(m)), Ft(BolgeMudurleri.GunlukMaas(m))));
                y.KV(Dil.L("Deneyim"), Dil.F("{0}. seviye · {1} gün", BolgeMudurleri.Seviye(m), m.gun));
                y.Bolum(Dil.L("İşleri"));
                y.KV(Dil.L("Yeni sözleşme"), m.imzalanan.ToString());
                y.KV(Dil.L("Yenileme"), m.yenilenen.ToString());
                y.KV(Dil.L("Verdiği karar"), m.kartKarari.ToString());
                y.KV(Dil.L("Dükkan seviyesi"), $"{m.yatirimSayisi} · {Ft(m.yatirimToplam)}");
                y.Bolum(Dil.L("Bütün müdürler"));
                y.KV(Dil.L("Müdürler"), $"{bm.Mudurler.Count} / {CityMap.I.UnlockLevel}");
                y.KV(Dil.L("Günlük maaş"), Ft(bm.GunlukToplamMaas));
                y.Kucuk(Dil.F("toplam ödenen {0}", Ft(bm.odenen)));
            }

            void BolgeYaz()
            {
                var map = CityMap.I;
                var bm = BolgeMudurleri.I;
                bool acik = bolge <= map.UnlockLevel;
                int top = 0, anl = 0;
                foreach (var s in map.Shops) { if (s.own || CityMap.RegionOf(s.tile) != bolge) continue; top++; if (s.contracted) anl++; }
                bBas.Ayarla(acik ? "bayrak" : "kilit", CityMap.DistrictNames[bolge], acik ? Dil.F("{0} dükkan · {1} anlaşmalı", top, anl) : Dil.F("{0} yeni dükkan", top));

                var m = acik ? Mudur : null;
                bool mudurAcik = acik && bm != null && BolgeMudurleri.Acik;
                U.Goster(mudurKart, m != null);
                U.Goster(mYok, m == null);
                U.Metin(mYok, !acik ? Dil.F("Kilitli: önce \"{0}\" bölgesini aç.", CityMap.DistrictNames[Mathf.Clamp(map.UnlockLevel + 1, 1, CityMap.DistrictNames.Length - 1)])
                            : mudurAcik ? Dil.L("Müdür yok: sözleşme yenilemeleri sana kart olarak gelir.") : Dil.F("Bölge müdürü {0}. bölgede açılır", 2));
                bool adayVar = mudurAcik && m == null;
                U.Goster(adayKap, adayVar);
                U.Goster(adayAra, adayVar);
                if (adayVar)
                {
                    adaylar.Esitle(bm.Adaylar);
                    bool y = bm.AdayYenilenebilir;
                    U.Metin(adayAra, y ? Dil.L("Aday ara") : Dil.L("Aday ara (3 günde bir)"));
                    if (adayAra.enabledSelf != y) adayAra.SetEnabled(y);
                    adayAra.EnableInClassList("k-ana", y && bm.Adaylar.Count == 0);
                }
                U.Goster(hucum.kok, m != null);
                if (m != null)
                {
                    int lv = BolgeMudurleri.Seviye(m), kalan = BolgeMudurleri.SonrakiSeviyeyeGun(m);
                    mPortre.Ayarla(m.ad, 2);
                    U.Metin(mAd, m.ad);
                    U.Metin(mAlt, Dil.F("Müdür · seviye {0}", lv));
                    mDeneyim.Ayarla(kalan > 0 ? m.gun / (float)(m.gun + kalan) : 1f, K.Yesil);
                    U.Metin(mMaas, Dil.F("{0}/gün", Ft(BolgeMudurleri.GunlukMaas(m))));
                    U.Metin(mKalan, kalan > 0 ? Dil.F("Sv {0}: {1} gün", lv + 1, kalan) : Dil.L("en üst"));
                    mSozlesme.anahtar.Yenile();
                    mYatirim.anahtar.Yenile();
                    U.Goster(mYuzde.kok, m.otoYatirim);
                    mYuzde.Yenile();
                    bool aktif = BolgeMudurleri.HucumAktif(m), hazir = BolgeMudurleri.HucumHazir(m);
                    hucum.Ayarla(Dil.L("Sipariş hücumu"), aktif ? Dil.L("sürüyor") : hazir ? Dil.F("2 saat sipariş ×{0:0.#}", BolgeMudurleri.HucumCarpanDegeri) : Dil.F("{0} hazır", ShortDate(GameClock.I.DateOf(m.hucumHazirGun))),
                                 aktif ? null : Dil.L("Başlat"), hazir, true, aktif ? "k-iyi" : "k-soluk");
                }
                U.Goster(filo.kok, acik);
                if (acik)
                {
                    int lv = FiloMerkezi.Seviye(bolge);
                    string kilit = FiloMerkezi.Kilit(bolge);
                    long bedel = FiloMerkezi.Bedel;
                    filo.Ayarla(lv > 0 ? Dil.F("Filo merkezi Sv {0}", lv) : Dil.L("Filo merkezi"), kilit.Length > 0 ? kilit : Dil.F("+{0} kurye hesabı", FiloMerkezi.HesapPerSeviye),
                                kilit.Length > 0 ? null : Ft(bedel), EconomyManager.I.FreeCash >= bedel, true, kilit.Length > 0 ? "k-soluk" : "k-iyi");
                }
            }
        }
    }
}
