using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Krem arayüz: Şirket › Para. Üç bölüm (başlıktaki seçenek kutusu; ui.financePage: 0 Ödenecek, 1–3 Gelir gider, 4 Ek para):
    ///  • Ödenecek: fatura, taksit, vergi, kurye kesimi, maaş, borçlar tarihe göre tek listede; sağda seçilinin tutarı ve ödeme düğmesi.
    ///  • Gelir gider: bugünün kalemleri çubukla, yanında dün; sağda kredi, vergi, sigorta, kurye hesapları, yatırım.
    ///  • Ek para: tefeci, çift ya da hiç, yatırım; tecrübe ve iflas.
    /// Eski Finans penceresinin ayrıntıları döküm kutusunda (UiFinans.BolumYaz, FaturalarKarti). Ortak parçalar: KremBilesen.cs.
    /// Stil: Resources/UI/Arayuz/Krem/ParaKrem.uss.
    /// </summary>
    public partial class GameUI
    {
        static UiSekme ParaKremKur() => new ParaKrem();

        class ParaKrem : KremSekmeB
        {
            enum Tur { Fatura, Gelecek, Taksit, Kesim, Yatacak, Vergi, VergiBorcu, BankaKredisi, Tefeci, Maas, Yatirim }

            class Odeme
            {
                public string anahtar, simge, ad, alt, ipucu;
                public Tur tur;
                public int gun;          // kalan gün (eksi: gecikti)
                public bool gunYok, kendi;   // kendi: kendiliğinden ödenir
                public long tutar;
                public Fatura f;
            }

            int Bolum => ui.financePage <= 0 ? 0 : ui.financePage >= 4 ? 2 : 1;

            K.SecenekP bolumSec;
            VisualElement[] sayfa;
            UiFinans dokum;

            // ---- ödenecek
            class OdemeSatiri { public K.SatirP s; public VisualElement simge, gunKutu; public Label gun, gunAd, kendi, tutar; public Odeme o; }
            readonly List<Odeme> odemeler = new List<Odeme>();
            readonly List<K.UyariOge> uyarilar = new List<K.UyariOge>();
            string secili = "";
            K.UyariP uyari;
            K.Sanal<string, Odeme, OdemeSatiri> liste;
            K.SayiP net, sabit, otuz;
            KB.BaslikP bas;
            Label tutar, hazir, eksik, alAlt;
            K.CubukP cubuk;
            VisualElement cubukAlt;
            readonly KB.BilgiP[] bilgi = new KB.BilgiP[3];
            K.AlP al;
            Button d1, d2;
            Action alTik, d1Tik, d2Tik;

            // ---- gelir gider
            class Kalem { public string ad, ipucu; public long bugun, dun; public bool gelir, toplam; }
            class KalemSatiri { public VisualElement kok, dolu, cizgi; public Label ad, bugun, dun; public string ipucu; }
            readonly List<Kalem> kalemler = new List<Kalem>();
            U.Liste<string, Kalem, KalemSatiri> kalemListe;
            long enBuyuk;
            Label dunBaslik, paketBasi;
            Button dunRapor, haftaRapor, erkenDg;
            VisualElement krediKart;
            Label krediNot, krediOran, krediKalan;
            K.CubukP krediCubuk;
            K.AlP krediAl;
            KB.KutucukP vergiK, sigortaK, hesapK, yatirimK;

            // ---- ek para
            class EkKart { public VisualElement kok, orta; public Label buyuk, alt; public Button d; public Action tik; }
            EkKart tefeci, kumar, yatirim;
            K.SecenekP kumarSec;
            VisualElement tecrubeKart, iflasKart;
            K.CubukP tecrubeCubuk;
            Label tecrubeDeger, tecrubeAlt, iflasAlt;
            Button iflasDg;

            protected override void Kur()
            {
                dokum = UiFinans.Dokum(ui);
                bolumSec = K.Secenek(Sag(), new[] { Dil.L("Ödenecek"), Dil.L("Gelir gider"), Dil.L("Ek para") }, () => Bolum,
                                     v => { ui.financePage = v == 0 ? 0 : v == 1 ? 1 : 4; Hemen(); });
                sayfa = new VisualElement[3];
                for (int i = 0; i < 3; i++) sayfa[i] = U.Gecirgen(kok, "k-govde");
                OdenecekKur(sayfa[0]);
                GelirKur(sayfa[1]);
                EkParaKur(sayfa[2]);
            }

            public override ScrollView AnaKaydir => Bolum == 0 ? liste.kaydir : null;

            void Dokum(string baslik, UiFinans.Bolum b) => ui.KremDokum(baslik, y => dokum.BolumYaz(y, b));

            protected override void Guncelle(bool agir)
            {
                bolumSec.Yenile();
                int b = Bolum;
                for (int i = 0; i < 3; i++) U.Goster(sayfa[i], i == b);
                if (b == 0) OdenecekYenile(agir);
                else if (b == 1) { if (agir) GelirYenile(); }
                else EkParaYenile();
            }

            // ================================================================== ödenecek

            void OdenecekKur(VisualElement ust)
            {
                var (sol, sag) = K.IkiBolme(ust);
                var alt = K.Sayilar(K.Kart(sol, "pk-ozet"));
                alt.AddToClassList("pk-sayilar");
                net = K.BuyukSayi(alt, Dil.L("bugün net"));
                ui.Ipucu(net.kok, () => Dil.F("{0} teslimat", EconomyManager.I.Today.deliveries));
                sabit = K.BuyukSayi(alt, Dil.L("günlük sabit gider"));
                U.Tikla(sabit.kok, () => Dokum(Dil.L("İşletme giderleri (günlük)"), UiFinans.Bolum.IsletmeGiderleri));
                ui.Ipucu(sabit.kok, () => Dil.L("Günlük sabit gider: her gece kesilen işletme giderleri (aşağıda kalem kalem) ve geliştirmelerin günlük işletme bedeli."));
                otuz = K.BuyukSayi(alt, Dil.L("30 günde ödenecek"));
                uyari = K.UyariSeridi(sol);
                liste = new K.Sanal<string, Odeme, OdemeSatiri>(KB.TamSatirKaydir(sol, 68f, out _), 68f, o => o.anahtar, OdemeKur, r => r.s.kok, OdemeYaz);

                bas = KB.Baslik(sag, "fis", 50f);
                ui.Ipucu(bas.kok, () => SeciliOdeme()?.ipucu);
                tutar = K.Yazi(sag, "", "k-buyuk", "pk-tutar");
                cubuk = K.Cubuk(sag);
                cubukAlt = K.Sira(sag, "pk-cubuk-alt");
                hazir = K.Yazi(cubukAlt, "");
                eksik = K.Yazi(cubukAlt, "", "k-kotu");
                K.Cizgi(sag);
                for (int i = 0; i < bilgi.Length; i++) bilgi[i] = KB.Bilgi(sag, "para", "");
                sag = K.Altlik(sag);
                al = K.Al(sag, () => alTik?.Invoke(), true);
                al.yazi.AddToClassList("k-tek");
                alAlt = K.Yazi(sag, "", "k-soluk", "k-sar", "kb-al-alt");
                var dg = U.Gecirgen(sag, "kb-dugmeler");
                d1 = K.Dugme(dg, "", () => d1Tik?.Invoke(), "k-esnek");
                d2 = K.Dugme(dg, "", () => d2Tik?.Invoke(), "k-esnek", "k-ana", "k-ara");
            }

            OdemeSatiri OdemeKur()
            {
                var r = new OdemeSatiri();
                r.s = K.Satir(null, () => { secili = r.o.anahtar; Hemen(); });
                r.gunKutu = U.Gecirgen(r.s.sol, "pk-gun");
                r.gun = K.Yazi(r.gunKutu, "", "k-orta");
                r.gunAd = K.Yazi(r.gunKutu, Dil.L("gün"), "pk-gun-ad");
                r.s.sol.style.flexDirection = FlexDirection.Row;
                r.simge = K.Simge(r.s.sol, "fis", 34f);
                r.kendi = K.Yazi(r.s.orta, Dil.L("kendi ödenir"), "k-soluk");
                r.tutar = K.Yazi(r.s.sag, "", "k-orta");
                ui.Ipucu(r.s.kok, () => r.o?.ipucu);
                return r;
            }

            void OdemeYaz(OdemeSatiri r, Odeme o)
            {
                r.o = o;
                r.s.Secili = o.anahtar == secili;
                U.Metin(r.s.ad, o.ad);
                U.Metin(r.s.alt, o.alt);
                K.SimgeAyarla(r.simge, o.simge);
                U.Goster(r.gun, !o.gunYok);
                U.Metin(r.gun, Mathf.Abs(o.gun).ToString());
                U.Metin(r.gunAd, o.gunYok ? Dil.L("her gece") : o.gun < 0 ? Dil.L("geç") : Dil.L("gün"));
                r.gunKutu.EnableInClassList("gece", o.gunYok);
                r.gunKutu.EnableInClassList("acil", !o.gunYok && o.gun <= 2 && !o.kendi);
                r.gunKutu.EnableInClassList("yakin", !o.gunYok && o.gun > 2 && o.gun <= 7 && !o.kendi);
                U.Goster(r.kendi, o.kendi);
                U.Goster(r.tutar, o.tutar > 0);
                U.Metin(r.tutar, Ft(o.tutar));
            }

            Odeme SeciliOdeme()
            {
                foreach (var o in odemeler) if (o.anahtar == secili) return o;
                return odemeler.Count > 0 ? odemeler[0] : null;
            }

            static int AyBasinaGun => GameClock.I.DaysInMonth - GameClock.I.DayOfMonth + 1;

            /// <summary>Bugünden sonraki ilk hesap kesimine (ayın 15'i, son günü) kalan gün.</summary>
            static int KesimeGun()
            {
                var c = GameClock.I;
                int d = c.Day;
                while (c.DayOfMonthOf(d) != 15 && !c.IsLastDayOfMonth(d)) d++;
                return d - c.Day;
            }

            /// <summary>Geçici verginin istenmesine kalan gün: Klasik oyunda her ay başı, ötekilerde çeyrek sonu.</summary>
            static int VergiyeGun()
            {
                var c = GameClock.I;
                int g = AyBasinaGun;
                if (Faturalar.Etkin) return g;
                for (int ay = c.Month; ay % 3 != 0; ay++) g += GameClock.MonthLength(ay + 1);
                return g;
            }

            void OdemeleriTopla()
            {
                odemeler.Clear();
                var e = EconomyManager.I;
                var clock = GameClock.I;
                var f = Faturalar.I;
                if (f != null && Faturalar.Etkin)
                {
                    foreach (var x in f.Liste)
                    {
                        if (x.kapandi) continue;
                        int gun = f.KalanGun(x);
                        odemeler.Add(new Odeme
                        {
                            anahtar = "f" + x.tur + "_" + x.no, tur = Tur.Fatura, f = x, simge = x.Vergi ? "tas" : "fis", ad = x.ad, gun = gun, tutar = x.Kalan, ipucu = x.aciklama,
                            alt = gun < 0 ? Dil.F("haciz {0} gün sonra", Mathf.Max(0, Faturalar.HacizGunu + gun + 1)) : gun == 0 ? Dil.L("bugün son gün")
                                  : x.tur == 0 ? Dil.F("{0}. fatura / {1}", x.no, Faturalar.SonFatura) : Dil.F("son gün {0}", GunYazisi(clock.Day + gun)),
                        });
                    }
                    if (f.GelecekFatura(out int gg, out long gt))
                        odemeler.Add(new Odeme
                        {
                            anahtar = "gelecek", tur = Tur.Gelecek, simge = "fis", ad = f.Ozgur ? Dil.L("İşletme faturası") : Dil.L("Gelecek fatura"), gun = Mathf.Max(0, gg) + (f.Ozgur ? Faturalar.Aralik : Faturalar.Vade), tutar = gt,
                            alt = f.Ozgur ? Dil.L("birikiyor") : Dil.F("{0} gün sonra gelir", Mathf.Max(0, gg)),
                            ipucu = f.Ozgur ? Dil.L("Kira, abonelikler, sigorta ve işletme kalemleri her gece gidere yazılır (kâr ve vergi aynı) ama kasadan haftalık faturayla çıkar.") : null,
                        });
                    if (f.TefeciBorc > 0)
                        odemeler.Add(new Odeme { anahtar = "tefeci", tur = Tur.Tefeci, simge = "para", ad = Dil.F("Tefeci {0}", Faturalar.Tefeci), gunYok = true, gun = 5, tutar = f.TefeciBorc,
                                                 alt = Dil.F("her gece kârının %{0:0}'i", f.TefeciPayi * 100f) });
                }
                if (e.taxDebt > 0)
                    odemeler.Add(new Odeme { anahtar = "vergiborcu", tur = Tur.VergiBorcu, simge = "tas", ad = Dil.L("Vergi borcu"), gun = 0, tutar = e.taxDebt, alt = Dil.L("her gün %2 büyür") });
                if (e.bankLoanRemaining > 0)
                    odemeler.Add(new Odeme { anahtar = "banka", tur = Tur.BankaKredisi, simge = "para", ad = Dil.L("Acil banka kredisi"), gun = 1, kendi = true, tutar = e.bankLoanRemaining,
                                             alt = Dil.F("her gün {0}", Ft(e.bankLoanDaily)) });
                var loan = FamilyLoan.I;
                var taksit = loan != null && !loan.Finished && !loan.Failed ? loan.NextDue : null;
                if (taksit != null)
                    odemeler.Add(new Odeme { anahtar = "taksit", tur = Tur.Taksit, simge = "para", ad = Dil.L("Kredi taksidi"), gun = loan.DaysUntil(taksit), tutar = taksit.Remaining, alt = Dil.F("{0} kaldı", Ft(loan.Remaining)),
                                             ipucu = Dil.L("Kredi taksiti gider değildir, vergiden düşülmez (faiz taksitlerin içinde). Erken ödemek taksiti kapatır; ama kasada kötü günler için yedek bırak.") });
                if (e.TotalCourierBalances > 0)
                {
                    int g = KesimeGun();
                    odemeler.Add(new Odeme { anahtar = "kesim", tur = Tur.Kesim, simge = "kart", ad = Dil.L("Kurye kazançları"), gun = g, kendi = true, tutar = e.TotalCourierBalances, alt = Dil.F("{0} kesimi", GunYazisi(clock.Day + g)),
                                             ipucu = Dil.L("Kurye kazançları hesaplarında birikir; ayın 15'i ve son günü kasandan ödenir.") });
                }
                if (e.Payouts.Count > 0)
                {
                    int ilk = int.MaxValue;
                    foreach (var p in e.Payouts) ilk = Mathf.Min(ilk, p.payDay);
                    odemeler.Add(new Odeme { anahtar = "yatacak", tur = Tur.Yatacak, simge = "kart", ad = Dil.L("Yatacak kurye ödemeleri"), gun = Mathf.Max(0, ilk - clock.Day), kendi = true, tutar = e.TotalPendingPayouts,
                                             alt = Dil.F("{0} ödeme", e.Payouts.Count) });
                }
                if (e.TahminiGeciciVergi > 0)
                    odemeler.Add(new Odeme { anahtar = "vergi", tur = Tur.Vergi, simge = "tas", ad = Dil.L("Geçici vergi"), gun = VergiyeGun(), tutar = e.TahminiGeciciVergi, alt = Dil.L("tahmini"),
                                             ipucu = EconomyManager.SiradakiVergiTarihi(clock.Month) });
                long maas = OperationsManager.I != null ? OperationsManager.I.MonthlySalary : 0;
                if (SupportManager.I != null) foreach (var a in SupportManager.I.Agents) maas += a.monthlySalary;
                if (maas > 0)
                    odemeler.Add(new Odeme { anahtar = "maas", tur = Tur.Maas, simge = "kulak", ad = Dil.L("Destek maaşları"), gun = AyBasinaGun, kendi = true, tutar = maas, alt = Dil.L("ay başında") });
                var yt = Yatirim.I;
                if (yt != null && yt.hedefAktif && yt.AktifTur != null)
                    odemeler.Add(new Odeme { anahtar = "yatirim", tur = Tur.Yatirim, simge = "el", ad = Dil.F("{0} hedefi", yt.AktifTur.ad), gun = yt.KalanGun, alt = yt.HedefMetni(yt.AktifTur) });
                odemeler.Sort((a, b) => { int s = a.gun.CompareTo(b.gun); return s != 0 ? s : string.CompareOrdinal(a.anahtar, b.anahtar); });
            }

            /// <summary>"11 Mart" (haftanın günü olmadan).</summary>
            static string GunYazisi(int gun) => ShortDate(GameClock.I.DateOf(gun));

            void OdenecekYenile(bool agir)
            {
                var e = EconomyManager.I;
                if (agir)
                {
                    OdemeleriTopla();
                    var sec = SeciliOdeme();
                    if (sec != null) secili = sec.anahtar;
                    liste.Esitle(odemeler);
                    UyarilariTopla();
                    uyari.Ayarla(uyarilar);
                    var dun = e.Yesterday ?? e.Today;
                    IsletmeGiderleri.Hesapla(dun.courierPay, dun.DeliveryProfit, out _, out long isletme, out _, out _, out _);
                    sabit.Ayarla(Ft(isletme + UpgradeManager.I.TotalDailyCost));
                    long t = 0;
                    foreach (var o in odemeler) if (!o.gunYok && o.gun <= 30) t += o.tutar;
                    otuz.Ayarla(Ft(t));
                }
                long n = e.Today.Profit - e.Today.penalties;
                net.Ayarla(KB.Isaretli(n), KB.ParaTonu(n));
                OdemeAyrinti(SeciliOdeme());
            }

            void UyarilariTopla()
            {
                uyarilar.Clear();
                var e = EconomyManager.I;
                var f = Faturalar.I;
                Action ekPara = () => { ui.financePage = 4; Hemen(); };
                if (f != null && Faturalar.Etkin && f.Gecikmis != null)
                    uyarilar.Add(new K.UyariOge { metin = Dil.F("Tahsilatçı bu gece kârının %{0:0}'ini alacak", f.TahsilatciBuGece * 100f), dugme = Dil.L("Ek para bul"), tik = ekPara });
                if (e.taxDebt > 0)
                    uyarilar.Add(new K.UyariOge { metin = Dil.F("Vergi borcu {0}, her gün %2 büyür", Ft(e.taxDebt)), dugme = Dil.L("Öde"), tik = () => { e.PayDebt(); Hemen(); } });
                var s = f != null && Faturalar.Etkin ? f.Siradaki : null;
                if (s != null && s != f.Gecikmis && e.FreeCash < s.Kalan && f.KalanGun(s) <= 4)
                    uyarilar.Add(new K.UyariOge { metin = Dil.F("Fatura için {0} eksik, {1} gün kaldı", Ft(s.Kalan - e.FreeCash), Mathf.Max(0, f.KalanGun(s))), dugme = Dil.L("Ek para bul"), tik = ekPara });
                var loan = FamilyLoan.I;
                if (loan != null && loan.Failed)
                    uyarilar.Add(new K.UyariOge { metin = Dil.L("Kredi ödenemedi, banka geri çağırdı ve şirket kapandı (test modunda devam ediyorsun).") });
                if (Yatirim.I != null && Yatirim.I.baski > 0)
                    uyarilar.Add(new K.UyariOge { metin = Dil.F("Yönetim kurulu baskısı: {0} kez hedef tutmadı.", Yatirim.I.baski), dugme = Dil.L("Şartlar"), tik = () => Dokum(Dil.L("Yatırım turları"), UiFinans.Bolum.Yatirim) });
            }

            void Dugmeler(string a, Action at, string b, Action bt)
            {
                U.Goster(d1, a != null); U.Metin(d1, a); d1Tik = at;
                U.Goster(d2, b != null); U.Metin(d2, b); d2Tik = bt;
            }

            void BilgiYaz(int i, string simge, string ad, string deger, string ton = null)
            {
                U.Goster(bilgi[i].kok, deger != null);
                if (deger == null) return;
                K.SimgeAyarla(bilgi[i].simge, simge);
                U.Metin(bilgi[i].ad, ad);
                bilgi[i].Ayarla(deger, ton);
            }

            void OdemeAyrinti(Odeme o)
            {
                var e = EconomyManager.I;
                bool v = o != null;
                U.Goster(tutar, v && o.tutar > 0);
                if (!v)
                {
                    bas.Ayarla("tik", Dil.L("Ödenecek bir şey yok"), null);
                    U.Goster(cubuk.kok, false); U.Goster(cubukAlt, false); U.Goster(al.kok, false); U.Goster(alAlt, false);
                    for (int i = 0; i < 3; i++) BilgiYaz(i, null, null, null);
                    Dugmeler(Dil.L("Ödenenler"), FaturaDokumu, null, null);
                    return;
                }
                string gun = o.gunYok ? o.alt : o.gun < 0 ? Dil.F("{0} gün gecikti", -o.gun) : o.kendi ? Dil.L("kendi ödenir") : Dil.F("son gün {0}", GunYazisi(GameClock.I.Day + o.gun));
                bas.Ayarla(o.simge, o.ad, gun);
                K.Ton(bas.alt, !o.kendi && !o.gunYok && o.gun <= 2 ? "k-vur" : "k-soluk");
                U.Metin(tutar, Ft(o.tutar));

                // Kendi ödenmeyen her kalemde: ne kadarı hazır
                long kasa = o.tur == Tur.Taksit ? e.money : e.FreeCash;   // taksit ana kasadan ödenir (FamilyLoan.Pay)
                bool cubukVar = !o.kendi && o.tutar > 0;
                U.Goster(cubuk.kok, cubukVar); U.Goster(cubukAlt, cubukVar);
                if (cubukVar)
                {
                    float oran = Mathf.Clamp01(Math.Max(0L, kasa) / (float)Math.Max(1L, o.tutar));
                    cubuk.Ayarla(oran, oran >= 1f ? K.Yesil : K.Sari);
                    U.Metin(hazir, Dil.F("{0} hazır", Ft(Math.Min(Math.Max(0L, kasa), o.tutar))));
                    U.Goster(eksik, kasa < o.tutar);
                    U.Metin(eksik, Dil.F("{0} eksik", Ft(o.tutar - kasa)));
                }
                long ort = Buyume.OrtalamaNet(7);
                if (!o.kendi && !o.gunYok && o.gun > 0 && ort > 0 && o.tutar > 0) BilgiYaz(0, "grafik", Dil.F("{0} günde kazanırsın", o.gun), KB.Isaretli(ort * o.gun), "k-iyi");
                else BilgiYaz(0, null, null, null);
                BilgiYaz(1, null, null, null);
                BilgiYaz(2, null, null, null);

                alTik = null;
                string alt = null;
                bool alVar = false;
                Dugmeler(null, null, null, null);
                switch (o.tur)
                {
                    case Tur.Fatura:
                    {
                        var f = Faturalar.I;
                        var x = o.f;
                        long puan = Tecrube.PuanFor(f.OdenenDongu + x.Kalan) - Tecrube.PuanFor(f.OdenenDongu);
                        if (puan > 0) BilgiYaz(1, "itibar", Dil.L("Ödeyince"), Dil.F("+{0} tecrübe", puan), "k-iyi");
                        if (x.tur == 0) BilgiYaz(2, "kart", Dil.L("Ödeyince"), Dil.L("1 kart seç"), "k-iyi");
                        alVar = true;
                        al.Ayarla(x.Kalan, kasa, null, Dil.L("Öde"));
                        alTik = () => { f.Ode(x); Hemen(); };
                        long ihtiyac = x.Kalan - Math.Max(0L, e.FreeCash);
                        bool borc = e.FreeCash < x.Kalan && f.TefeciAcik(ihtiyac);
                        Dugmeler(Dil.L("Kâğıdı aç"), () => ui.FaturaKagidiniAc(x.no), borc ? Dil.L("Borç bul") : null, borc ? (Action)(() => TefeciSor(f.TefeciTeklif(ihtiyac))) : null);
                        break;
                    }
                    case Tur.Gelecek:
                        alt = Faturalar.I.Ozgur ? Dil.L("Tutar her gece büyür.") : null;
                        Dugmeler(Dil.L("Ödenenler"), FaturaDokumu, null, null);
                        break;
                    case Tur.Taksit:
                    {
                        var loan = FamilyLoan.I;
                        BilgiYaz(1, "itibar", Dil.L("Kredi notu"), $"{loan.Trust} / {loan.maxTrust}", loan.Trust < loan.maxTrust / 2 ? "k-vur" : null);
                        alVar = true;
                        al.Ayarla(o.tutar, e.money, null, Dil.L("Taksiti öde"));
                        long t = o.tutar;
                        alTik = () => { loan.Pay(t); Hemen(); };
                        Dugmeler(Dil.L("Taksit planı"), () => Dokum(Dil.L("Kurulum kredisi"), UiFinans.Bolum.Kredi), null, null);
                        break;
                    }
                    case Tur.VergiBorcu:
                        alVar = true;
                        al.Ayarla(Dil.F("Öde · {0}", Ft(o.tutar)), K.AlDurum.Alinir);   // PayDebt kasa yetmese de çalışır (eski pencere gibi)
                        alTik = () => { e.PayDebt(); Hemen(); };
                        break;
                    case Tur.Tefeci:
                    {
                        var f = Faturalar.I;
                        BilgiYaz(1, "para", Dil.L("Aldığın"), Ft(f.TefeciAnapara));
                        BilgiYaz(2, "ay", Dil.L("Şimdiye dek kestiği"), Ft(f.TefeciKesilen), "k-kotu");
                        alVar = true;
                        al.Ayarla(f.TefeciBorc, e.FreeCash, null, Dil.L("Borcu kapat"));
                        alTik = () => { f.TefeciyeOde(); Hemen(); };
                        break;
                    }
                    case Tur.Vergi:
                        BilgiYaz(1, "tas", Dil.L("Ortalama vergi"), $"%{EconomyManager.EffectiveTaxRate(Math.Max(0L, e.Year.Profit)) * 100f:0.0}");
                        BilgiYaz(2, "tik", Dil.L("Bu yıl ödenen"), Ft(e.GeciciVergiOdenen));
                        Dugmeler(Dil.L("Vergi dökümü"), () => Dokum(Dil.L("Bu yılın vergisi"), UiFinans.Bolum.Vergi), null, null);
                        break;
                    case Tur.Kesim:
                    case Tur.Yatacak:
                        Dugmeler(Dil.L("Kurye hesapları"), () => Dokum(Dil.L("Kurye hesapları"), UiFinans.Bolum.KuryeOdemeleri), null, null);
                        break;
                    case Tur.Maas:
                        Dugmeler(Dil.L("Destek ekibine bak"), () => ui.SekmeyeGit(Tab.Destek), null, null);
                        break;
                    case Tur.Yatirim:
                        Dugmeler(Dil.L("Şartlar"), () => Dokum(Dil.L("Yatırım turları"), UiFinans.Bolum.Yatirim), null, null);
                        break;
                }
                U.Goster(al.kok, alVar);
                U.Goster(alAlt, alt != null);
                U.Metin(alAlt, alt);
            }

            /// <summary>Bütün fatura dökümü: liste, ödenenler, kartlar, özel siparişler, tefeci, çift ya da hiç (eski fatura kartı).</summary>
            void FaturaDokumu() => ui.KremDokum(Dil.L("Faturalar"), ui.FaturalarKarti);

            void TefeciSor(long t)
            {
                var f = Faturalar.I;
                ui.AskConfirm(Dil.L("Tefeciden borç"),
                    Dil.F("{0} {1} verir; geri ödemen {2}. Ödeyene kadar her gece dünkü kârının ", Faturalar.Tefeci, Ft(t), Ft(f.TefeciGeriOdeme(t))) +
                    Dil.L("%5–10'unu payı olarak alır (borçtan düşmez); iki haftayı geçerse payı ikiye katlanır."),
                    Dil.L("Al"), () => { f.TefecidenAl(t); Hemen(); });
            }

            // ================================================================== gelir gider

            void GelirKur(VisualElement ust)
            {
                var iki = U.Gecirgen(ust, "k-iki");
                var sol = K.Kart(iki, "k-sol", "pk-gg-kart");
                var b = K.Sira(sol, "pk-gg-bas");
                K.Yazi(b, Dil.L("Bugün"), "k-orta");
                K.Bosluk(b);
                dunBaslik = K.Yazi(b, Dil.L("dün"), "k-soluk");
                var kap = K.Kaydir(sol).contentContainer;
                kalemListe = new U.Liste<string, Kalem, KalemSatiri>(kap, k => k.ad, _ => KalemKur(kap), r => r.kok, KalemYaz);
                var alt = K.Sira(sol, "pk-gg-alt");
                dunRapor = K.Dugme(alt, Dil.L("Dünün raporu"), () => { var e = EconomyManager.I; EventManager.I.Push(new GameEvent(e.LastDailyReportTitle, e.LastDailyReport)); });
                haftaRapor = K.Dugme(alt, Dil.L("Geçen hafta"), () => { var e = EconomyManager.I; EventManager.I.Push(new GameEvent(e.LastWeeklyReportTitle, e.LastWeeklyReport)); }, "k-ara");
                K.Dugme(alt, Dil.L("Hareketler"), () => Dokum(Dil.L("Hesap hareketleri"), UiFinans.Bolum.Hareketler), "k-ara");
                K.Bosluk(alt);
                paketBasi = K.Yazi(alt, "", "k-tek");
                ui.Ipucu(paketBasi, () => Dil.L("Teslimat kârı = komisyon + teslimat ücreti − kurye ödemeleri − boost. Net kâr = teslimat kârı − diğer giderler + diğer gelirler."));

                var sag = K.Kaydir(iki);
                sag.AddToClassList("pk-gg-sag");
                var s = sag.contentContainer;
                krediKart = K.Kart(s, "pk-kredi");
                var kb = K.Sira(krediKart);
                K.Simge(kb, "para", 32f);
                var ka = K.Yazi(kb, Dil.L("Kurulum kredisi"), "k-orta", "k-tek", "k-esnek", "k-ara");
                ui.Ipucu(ka, () => Dil.L("Kredi taksiti gider değildir, vergiden düşülmez (faiz taksitlerin içinde). Erken ödemek taksiti kapatır; ama kasada kötü günler için yedek bırak."));
                krediNot = K.Yazi(kb, "", "k-iyi", "k-ara");
                ui.Ipucu(krediNot, () => Dil.L("Taksitleri vadesinde ödedikçe yükselir, kaçırınca düşer."));
                krediCubuk = K.Cubuk(krediKart, "k-alt-ara");
                var kc = K.Sira(krediKart, "pk-cubuk-alt");
                krediOran = K.Yazi(kc, "");
                krediKalan = K.Yazi(kc, "");
                var kd = U.Gecirgen(krediKart, "kb-dugmeler");
                krediAl = K.Al(kd, () => { var t = FamilyLoan.I?.NextDue; if (t != null) { FamilyLoan.I.Pay(t.Remaining); Hemen(); } });
                krediAl.kok.AddToClassList("k-esnek");
                erkenDg = K.Dugme(kd, Dil.L("Erken öde"), () => K.Menu(erkenDg, ErkenOdeme()), "k-ara");

                vergiK = KB.Kutucuk(s, "tas", () => Dokum(Dil.L("Bu yılın vergisi"), UiFinans.Bolum.Vergi));
                sigortaK = KB.Kutucuk(s, "kalp", () => Dokum(Dil.L("Kurye sigortası"), UiFinans.Bolum.Sigorta));
                hesapK = KB.Kutucuk(s, "kart", () => Dokum(Dil.L("Kurye hesapları"), UiFinans.Bolum.KuryeOdemeleri));
                yatirimK = KB.Kutucuk(s, "el", () => Dokum(Dil.L("Yatırım turları"), UiFinans.Bolum.Yatirim));
            }

            List<K.MenuOge> ErkenOdeme()
            {
                var l = new List<K.MenuOge>();
                var loan = FamilyLoan.I;
                var e = EconomyManager.I;
                if (loan == null) return l;
                long kalan = loan.Remaining;
                if (kalan > 50000)
                    l.Add(new K.MenuOge(Dil.F("{0} erken öde", Ft(50000)), () => ui.ConfirmIfExpensive(50000, Dil.L("Krediye erken ödeme"),
                          Dil.F("{0} kredisine {1} erken ödensin mi? Serbest kasan {2}.", FamilyLoan.Banka, Ft(50000), Ft(e.FreeCash)), () => { loan.Pay(50000); Hemen(); }), e.money >= 50000));
                l.Add(new K.MenuOge(Dil.F("Tamamını öde ({0})", Ft(kalan)), () => { loan.Pay(kalan); Hemen(); }, e.money >= kalan));
                l.Add(new K.MenuOge(Dil.L("Taksit planı"), () => Dokum(Dil.L("Kurulum kredisi"), UiFinans.Bolum.Kredi)));
                return l;
            }

            KalemSatiri KalemKur(VisualElement ust)
            {
                var r = new KalemSatiri { kok = K.Kolon(ust, "pk-gg-dis") };
                r.cizgi = K.Cizgi(r.kok);
                var s = K.Sira(r.kok, "pk-gg");
                r.ad = K.Yazi(s, "", "k-tek", "pk-gg-ad");
                var c = U.Gecirgen(s, "pk-gg-kap");
                r.dolu = U.Gecirgen(c, "pk-gg-dolu");
                r.bugun = K.Yazi(s, "", "pk-gg-a");
                r.dun = K.Yazi(s, "", "k-soluk", "pk-gg-b");
                ui.Ipucu(r.kok, () => r.ipucu ?? (r.ad.isElided ? r.ad.text : null));
                return r;
            }

            void KalemYaz(KalemSatiri r, Kalem k)
            {
                r.ipucu = k.ipucu;
                U.Metin(r.ad, k.ad);
                r.ad.EnableInClassList("k-orta", k.toplam);
                r.bugun.EnableInClassList("k-orta", k.toplam);
                U.Goster(r.cizgi, k.toplam || k == ilkGider);
                float w = Mathf.Round(Mathf.Clamp01(Math.Abs(k.bugun) / (float)Math.Max(1L, enBuyuk)) * 1000f) / 10f;
                var l = Length.Percent(w);
                if (r.dolu.style.width != l) r.dolu.style.width = l;
                U.Zemin(r.dolu, k.toplam ? k.bugun < 0 ? K.Kirmizi : K.Sari : k.gelir ? K.Yesil : K.Turuncu);
                U.Metin(r.bugun, k.toplam ? KB.Isaretli(k.bugun) : k.bugun == 0 ? Ft(0) : (k.gelir ? "+" : "−") + Ft(k.bugun));
                K.Ton(r.bugun, k.bugun == 0 ? "k-soluk" : k.toplam ? KB.ParaTonu(k.bugun) : k.gelir ? "k-iyi" : "k-kotu");
                U.Metin(r.dun, EconomyManager.I.Yesterday != null ? Ft(k.dun) : "–");
            }

            Kalem ilkGider;

            void GelirYenile()
            {
                var e = EconomyManager.I;
                var a = e.Today;
                var b = e.Yesterday;
                kalemler.Clear();
                ilkGider = null;
                void Ekle(string ad, Func<PeriodStats, long> f, bool gelir, bool hep, string ipucu = null)
                {
                    long x = f(a), y = b != null ? f(b) : 0;
                    if (!hep && x == 0 && y == 0) return;
                    var k = new Kalem { ad = ad, bugun = x, dun = y, gelir = gelir, ipucu = ipucu };
                    if (!gelir && ilkGider == null) ilkGider = k;
                    kalemler.Add(k);
                }
                Ekle(Dil.L("Komisyon"), s => s.commission, true, true);
                Ekle(Dil.L("Teslimat ücreti"), s => s.fees, true, true);
                Ekle(Dil.L("Diğer gelir"), s => s.otherIncome, true, false, Dil.L("Kilometre taşı ödülleri, sigorta komisyonu, kurye kesintileri."));
                Ekle(Dil.L("Kurye ödemesi"), s => s.courierPay, false, true);
                Ekle(Dil.L("Primler ve ödüller"), s => s.boosts + s.rewards, false, true);
                // En büyük üç gider kalemi ayrı, kalanı tek satır (dökümü ipucunda)
                sira.Clear();
                for (int i = 0; i < a.byCategory.Length; i++) if (a.byCategory[i] > 0 || b != null && b.byCategory[i] > 0) sira.Add(i);
                sira.Sort((x, y) => Buyuk(y).CompareTo(Buyuk(x)));
                long Buyuk(int i) => Math.Max(a.byCategory[i], b != null ? b.byCategory[i] : 0L);
                int tek = sira.Count <= 4 ? sira.Count : 3;
                for (int i = 0; i < tek; i++) { int c = sira[i]; Ekle(PeriodStats.CategoryNames[c], s => s.byCategory[c], false, true); }
                if (sira.Count > tek)
                {
                    var kalan = sira.GetRange(tek, sira.Count - tek);
                    var sb = new System.Text.StringBuilder();
                    foreach (int c in kalan) sb.Append(sb.Length > 0 ? "\n" : "").Append(PeriodStats.CategoryNames[c]).Append(" ").Append(Ft(a.byCategory[c]));
                    Ekle(Dil.L("Diğer giderler"), s => { long t = 0; foreach (int c in kalan) t += s.byCategory[c]; return t; }, false, true, sb.ToString());
                }
                Ekle(Dil.L("Cezalar"), s => s.penalties, false, false, Dil.L("Vergi cezası ve faizi (vergiden düşülmez)."));
                enBuyuk = 1;
                foreach (var k in kalemler) enBuyuk = Math.Max(enBuyuk, k.bugun);
                long n = a.Profit - a.penalties;
                enBuyuk = Math.Max(enBuyuk, Math.Abs(n));
                kalemler.Add(new Kalem { ad = Dil.L("Kalan"), bugun = n, dun = b != null ? b.Profit - b.penalties : 0, toplam = true });
                kalemListe.Esitle(kalemler);
                U.Goster(dunBaslik, b != null);
                U.Goster(dunRapor, !string.IsNullOrEmpty(e.LastDailyReport));
                U.Goster(haftaRapor, !string.IsNullOrEmpty(e.LastWeeklyReport));
                var paket = a.deliveries > 0 ? a : b;
                U.Goster(paketBasi, paket != null && paket.deliveries > 0);
                if (paket != null && paket.deliveries > 0) U.Metin(paketBasi, Dil.F("Paket başı {0}", Ft(paket.DeliveryProfit / paket.deliveries)));

                var loan = FamilyLoan.I;
                bool kredi = loan != null && loan.Toplam > 0;
                U.Goster(krediKart, kredi);
                if (kredi)
                {
                    float oran = loan.Finished ? 1f : loan.TotalPaid / (float)Math.Max(1L, loan.Toplam);
                    krediCubuk.Ayarla(oran, K.Yesil);
                    U.Metin(krediNot, Dil.F("not {0} / {1}", loan.Trust, loan.maxTrust));
                    K.Ton(krediNot, loan.Trust < loan.maxTrust / 2 ? "k-vur" : "k-iyi");
                    U.Metin(krediOran, Dil.F("%{0:0} ödendi", oran * 100f));
                    U.Metin(krediKalan, loan.Finished ? Dil.L("borç bitti") : Dil.F("{0} kaldı", Ft(loan.Remaining)));
                    var t = loan.Finished || loan.Failed ? null : loan.NextDue;
                    U.Goster(krediAl.kok.parent, t != null);
                    if (t != null) krediAl.Ayarla(t.Remaining, e.money, null, Dil.L("Taksit"));
                }
                long vergilenen = Math.Max(0L, e.Year.Profit);
                vergiK.Ayarla(Dil.L("Bu yılın vergisi"), Dil.F("tahmini {0} · %{1:0.#}", Ft(EconomyManager.ProgressiveTax(vergilenen)), EconomyManager.EffectiveTaxRate(vergilenen) * 100f), Dil.L("Aç"));
                sigortaK.Ayarla(Dil.L("Kurye sigortası"), e.HasInsurancePartner ? e.Plan.name : Dil.L("henüz anlaşma yok"), e.HasInsurancePartner ? Dil.L("Aç") : Dil.L("Seç"), true, !e.HasInsurancePartner);
                hesapK.Ayarla(Dil.L("Kurye hesapları"), Dil.F("{0} birikti · kesim {1}", Ft(e.TotalCourierBalances), GunYazisi(GameClock.I.Day + KesimeGun())), Dil.L("Aç"));
                var yt = Yatirim.I;
                U.Goster(yatirimK.kok, yt != null);
                if (yt != null) yatirimK.Ayarla(Dil.L("Yatırım turu"), yt.Durum, Dil.L("Aç"));
            }

            readonly List<int> sira = new List<int>();

            // ================================================================== ek para

            void EkParaKur(VisualElement ust)
            {
                var kay = K.Kaydir(ust).contentContainer;
                var ustSira = K.Sira(kay, "pk-ekler");
                tefeci = EkKur(ustSira, "para", Dil.F("Tefeci {0}", Faturalar.Tefeci),
                               Dil.L("Hızlı ama pahalı para: %10 faiz (Tefecinin dostu rozetiyle %5), borç sürdükçe her gece dünkü kârın %5–10'u ") +
                               Dil.L("payı olarak gider (borçtan düşmez), 14 günü geçince pay ikiye katlanır. Borcu ödeyince 5 gün yeniden vermez."));
                kumar = EkKur(ustSira, "kupa", Dil.L("Çift ya da hiç"), null);
                kumarSec = K.Secenek(kumar.orta, new[] { "%10", "%25", "%50" }, () => ui.kumarSecim, v => { ui.kumarSecim = v; Hemen(); });
                for (int i = 0; i < 3; i++) kumarSec.Metin(i, new[] { "%10", "%25", "%50" }[i]);   // öteki dillerde "10%"
                yatirim = EkKur(ustSira, "el", Dil.L("Yatırım"),
                                Dil.L("Şirket büyüyünce yatırımcılar teklif getirir: para karşılığında şirketin bir payı ve süreli büyüme hedefleri. ") +
                                Dil.L("Hedefi tutturursan sonraki tur daha iyi gelir; tutturamazsan yönetim kurulu baskısı başlar ve sonraki tur ucuzlar. ") +
                                Dil.L("Şirketi satınca marka puanı, şirket değerinin sana düşen payından hesaplanır."));
                yatirim.kok.AddToClassList("kb-son");
                yatirim.tik = () => Dokum(Dil.L("Yatırım turları"), UiFinans.Bolum.Yatirim);

                tecrubeKart = U.Tikla(K.Kart(kay, "k-serit", "pk-serit", "tiklanir"), FaturaDokumu);
                K.Simge(tecrubeKart, "itibar", 38f);
                K.Yazi(tecrubeKart, Dil.L("Tecrübe"), "k-orta", "k-sabit", "k-ara");
                tecrubeCubuk = K.Cubuk(tecrubeKart, "k-serit-cubuk");
                tecrubeDeger = K.Yazi(tecrubeKart, "", "k-orta", "k-sabit");
                tecrubeAlt = K.Yazi(tecrubeKart, "", "k-soluk", "k-tek", "k-ara");
                ui.Ipucu(tecrubeKart, () => Dil.F("Bekleyen {0} puan iflas ya da satışta kalıcı olur. Kalıcı puanın {1}, {2}. döngü. Kartların ve özel sipariş türlerin için tıkla.",
                                                  Faturalar.I != null ? Faturalar.I.BekleyenTecrube : 0, Tecrube.Veri.puan, Tecrube.Veri.dongu));

                iflasKart = K.Kart(kay, "k-serit", "pk-serit");
                K.Simge(iflasKart, "kilit", 30f);
                K.Yazi(iflasKart, Dil.L("İflas edip yeniden başla"), "k-orta", "k-tek", "k-ara");
                K.Bosluk(iflasKart);
                iflasAlt = K.Yazi(iflasKart, "", "k-soluk", "k-tek", "k-ara");
                iflasDg = K.Dugme(iflasKart, Dil.L("İflas et"), IflasSor, "k-ara");
                ui.Ipucu(iflasKart, () => Dil.L("Döngüyü kendin kapatabilirsin: bu döngüde faturalara ödediğin para tecrübe puanı olur, şirket ve kayıt silinir, ") +
                                          Dil.L("kurulum ekranında puanları harcayıp yeni bir şirketle daha güçlü başlarsın. Faturalar artık yetişmiyorsa erken iflas iyi bir hamledir."));
            }

            EkKart EkKur(VisualElement ust, string simge, string ad, string ipucu)
            {
                var k = new EkKart { kok = K.Kart(ust, "pk-ek") };
                var b = K.Sira(k.kok);
                K.Simge(b, simge, 40f);
                K.Yazi(b, ad, "k-orta", "k-tek", "k-esnek", "k-ara");
                if (ipucu != null) K.Soru(b, () => ipucu);
                k.buyuk = K.Yazi(k.kok, "", "k-buyuk", "pk-ek-sayi");
                k.alt = K.Yazi(k.kok, "", "k-soluk", "k-sar");
                k.orta = K.Kolon(k.kok, "k-alt-ara");
                K.Bosluk(k.kok);
                k.d = K.Dugme(k.kok, "", () => k.tik?.Invoke());
                return k;
            }

            static void EkYaz(EkKart k, string buyuk, string alt, string dg, bool etkin, bool ana)
            {
                U.Metin(k.buyuk, buyuk);
                U.Metin(k.alt, alt);
                U.Goster(k.d, dg != null);
                U.Metin(k.d, dg);
                if (k.d.enabledSelf != etkin) k.d.SetEnabled(etkin);
                k.d.EnableInClassList("k-ana", ana && etkin);
                k.d.EnableInClassList("k-pasif", !etkin);
            }

            void EkParaYenile()
            {
                var f = Faturalar.I;
                var e = EconomyManager.I;
                bool klasik = f != null && Faturalar.Etkin;   // senaryolarda fatura döngüsü yok: tefeci, bahis, tecrübe, iflas da yok
                U.Goster(tefeci.kok, klasik); U.Goster(kumar.kok, klasik); U.Goster(tecrubeKart, klasik); U.Goster(iflasKart, klasik);
                if (klasik)
                {
                    if (f.TefeciBorc > 0)
                    {
                        EkYaz(tefeci, Ft(f.TefeciBorc), Dil.F("borcun; her gece kârının %{0:0}'i gidiyor", f.TefeciPayi * 100f), Dil.L("Borcu kapat"), e.FreeCash >= f.TefeciBorc, true);
                        tefeci.tik = () => { f.TefeciyeOde(); Hemen(); };
                    }
                    else if (!f.TefeciMusait) EkYaz(tefeci, "—", Dil.L("birkaç gün borç vermiyor"), Dil.L("Borç al"), false, false);
                    else
                    {
                        long t = f.TefeciSinir;
                        EkYaz(tefeci, Ft(t), Dil.F("geri ödeme {0}, her gece kârından pay alır", Ft(f.TefeciGeriOdeme(t))), Dil.L("Borç al"), true, true);
                        tefeci.tik = () => TefeciSor(t);
                    }

                    float[] oran = { 0.10f, 0.25f, 0.50f };
                    long bahis = (long)(Math.Max(0L, e.FreeCash) * oran[Mathf.Clamp(ui.kumarSecim, 0, 2)]) / 4000 * 4000;
                    bool oynandi = f.KumarBugunOynandi;
                    kumarSec.Yenile();
                    U.Goster(kumarSec.kok, !oynandi);
                    string gecmis = f.KumarKazanc + f.KumarKayip > 0 ? "\n" + Dil.F("{0} kazandın, {1} kaybettin · net {2}", f.KumarKazanc, f.KumarKayip, KB.Isaretli(f.KumarNet)) : "";
                    EkYaz(kumar, oynandi ? "—" : Ft(bahis), (oynandi ? Dil.L("Bugün oynadın. Yarın yine.") : Dil.F("şans %{0:0}, günde 1 kez", f.KumarSansi * 100f)) + gecmis,
                          Dil.L("Yazı tura at"), !oynandi && bahis > 0, false);
                    kumar.tik = () => ui.AskConfirm(Dil.L("Çift ya da hiç"), Dil.F("{0} ortaya konacak. %{1:0} ihtimalle iki katı geri gelir, yoksa gider.", Ft(bahis), f.KumarSansi * 100f),
                                                    Dil.L("At"), () => { f.CiftYaDaHic(bahis); Hemen(); });

                    long b = Tecrube.PuanBasina, kalan = f.OdenenDongu % b;
                    tecrubeCubuk.Ayarla(kalan / (float)b, K.Yesil);
                    U.Metin(tecrubeDeger, "+" + f.BekleyenTecrube);
                    U.Metin(tecrubeAlt, Dil.F("{0} / {1} · {1} fatura = 1 tecrübe", Ft(kalan), Ft(b)));

                    bool acik = Tecrube.Veri.elleIflas;
                    iflasKart.EnableInClassList("soluk", !acik);
                    U.Goster(iflasDg, acik);
                    U.Metin(iflasAlt, acik ? Dil.F("+{0} tecrübe", f.BekleyenTecrube) : Dil.L("ilk iflastan sonra açılır"));
                }
                var yt = Yatirim.I;
                U.Goster(yatirim.kok, yt != null);
                if (yt == null) return;
                EkYaz(yatirim, Dil.F("payın %{0:0}", yt.pay * 100f), yt.Durum, Dil.L("Şartlar"), true, false);
            }

            void IflasSor()
            {
                var f = Faturalar.I;
                ui.AskConfirm(Dil.L("İflas et"),
                    Dil.F("{0} kapanacak, kayıt silinecek. Bu döngüde faturalara {1} ödedin: +{2} tecrübe puanı ", CompanyProfile.Name, Ft(f.OdenenDongu), f.BekleyenTecrube) +
                    Dil.F("kalıcı olur (toplam {0}).", Tecrube.Veri.puan + f.BekleyenTecrube),
                    Dil.L("Evet, iflas et"), () => f.IflasEt(false));
            }
        }
    }
}
