using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Krem arayüz: İşletme › Kampanya. Solda dokuz aç-kapa kartı (akşam ve öğle primi, kötü hava, hafta sonu, sürpriz prim, haftalık ve
    /// aylık ödül, dükkanları öne çıkarma, abonelik) ve bugünün saat şeridi; sağda seçili kartın ayarları − / + ile, en altta gider.
    /// Sağ taraf yalnız seçim değişince kurulur; değerler <see cref="yenile"/> listesiyle güncellenir. Uzun açıklamalar "?" ipucunda.
    /// Ortak parçalar: KremBilesen.cs. Stil: Resources/UI/Arayuz/Krem/KampanyaKrem.uss.
    /// </summary>
    public partial class GameUI
    {
        static UiSekme KampanyaKremKur() => new KampanyaKrem();

        class KampanyaKrem : KremSekmeB
        {
            enum Tur { Aksam, Ogle, Hava, HaftaSonu, Surpriz, Haftalik, Aylik, OneCikarma, Abonelik }

            class Kart
            {
                public Tur tur;
                public string simge, ad;
                public VisualElement kok, kilit;
                public Label alt, deger;
                public K.AnahtarP anahtar;
            }

            readonly List<Kart> kartlar = new List<Kart>();
            Tur secili = Tur.Aksam;
            Tur? kurulan;
            bool kurulanAbonelik;

            VisualElement gunSerit, gunYazi, simdiCizgi;
            string gunImza = "";

            KB.BaslikP bas;
            string soruMetni = "";
            K.AnahtarP basAnahtar;
            VisualElement icerik;
            readonly List<Action> yenile = new List<Action>();
            KB.BilgiP bugunGider, haftaGider;

            static CampaignManager C => CampaignManager.I;
            static string Yuzde(float v) => $"%{v * 100f:0}";
            static float Yuzde5(float v, int adim, float az, float cok) => Mathf.Clamp(Mathf.Round(v * 20f + adim) / 20f, az, cok);

            protected override void Kur()
            {
                var (sol, sag) = K.IkiBolme(kok);
                var kay = K.Kaydir(sol);
                var izgara = U.Gecirgen(kay.contentContainer, "kmp-izgara");
                KartKur(izgara, Tur.Aksam, "ay", Dil.L("Akşam primi"));
                KartKur(izgara, Tur.Ogle, "gunes", Dil.L("Öğle primi"));
                KartKur(izgara, Tur.Hava, "yagmur", Dil.L("Kötü hava"));
                KartKur(izgara, Tur.HaftaSonu, "takvim", Dil.L("Hafta sonu"));
                KartKur(izgara, Tur.Surpriz, "enerji", Dil.L("Sürpriz prim"));
                KartKur(izgara, Tur.Haftalik, "kupa", Dil.L("Haftalık ödül"));
                KartKur(izgara, Tur.Aylik, "kupa", Dil.L("Aylık ödül"));
                KartKur(izgara, Tur.OneCikarma, "megafon", Dil.L("Öne çıkarma"));
                KartKur(izgara, Tur.Abonelik, "itibar", Dil.L("Abonelik"));

                var g = K.Sira(sol, "kmp-gun");
                K.Yazi(g, Dil.L("Bugün"), "k-orta", "k-sabit");
                var gk = K.Kolon(g, "kmp-gun-kol");
                gunYazi = U.Gecirgen(gk, "kmp-gun-yazi");
                gunSerit = U.El(gk, "kmp-gun-serit");
                var saatler = U.Gecirgen(gk, "kmp-gun-saat");
                for (int h = 0; h <= 24; h += 3) Etiket(saatler, h, h.ToString("00"), "k-soluk");
                simdiCizgi = U.Gecirgen(gunSerit, "kmp-simdi");
                ui.Ipucu(gunSerit, GunIpucu);

                bas = KB.Baslik(sag, "ay", 46f);
                K.Soru(bas.sag, () => soruMetni);
                basAnahtar = K.Anahtar(bas.sag, () => Acik(secili), v => { Ayarla(secili, v); Hemen(); });
                K.Cizgi(sag);
                icerik = K.Kolon(sag, "kmp-icerik");
                K.Bosluk(sag);
                bugunGider = KB.Bilgi(sag, "para", Dil.L("Bugünkü gider"), Dil.L("Kampanyalar şirketin kârından ödenir; müşterinin teslimat ücretine yansımaz. Boost saatinde çevrimdışı kuryeler ") +
                                      Dil.L("çevrimiçi olmaya daha istekli olur, kuryeler sipariş reddetmez ve aynı anda +1 paket alır."));
                haftaGider = KB.Bilgi(sag, null, Dil.L("Bu hafta"));
                haftaGider.ad.AddToClassList("k-soluk");
            }

            // ================================================================== kartlar

            void KartKur(VisualElement ust, Tur t, string simge, string ad)
            {
                var k = new Kart { tur = t, simge = simge, ad = ad };
                // Üçer üçer satır kabı: UI Toolkit sarılan (flex-wrap) satırların yüksekliğini yanlış hesaplayabiliyor
                if (kartlar.Count % 3 == 0) U.Gecirgen(ust, "kmp-kart-sira");
                k.kok = U.Tikla(K.Kart(ust[ust.childCount - 1], "kmp-kart", "tiklanir"), () => { secili = t; Hemen(); });
                var b = K.Sira(k.kok);
                K.Simge(b, simge, 34f);
                K.Bosluk(b);
                k.anahtar = K.Anahtar(b, () => Acik(t), v => { secili = t; Ayarla(t, v); Hemen(); });
                k.kilit = K.Simge(b, "kilit", 25f);
                var adYazi = K.Yazi(k.kok, ad, "k-orta", "k-tek");
                var a = K.Sira(k.kok);
                k.alt = K.Yazi(a, "", "k-soluk", "k-tek", "k-esnek");
                k.deger = K.Yazi(a, "", "k-ara", "k-sabit");
                ui.Ipucu(k.kok, () => adYazi.isElided || k.alt.isElided ? ad + "\n" + k.alt.text : null);
                kartlar.Add(k);
            }

            static bool Acik(Tur t)
            {
                if (C == null) return false;
                switch (t)
                {
                    case Tur.Aksam: return C.aksamPrimi;
                    case Tur.Ogle: return C.oglePrimi;
                    case Tur.Hava: return C.weatherBoost;
                    case Tur.HaftaSonu: return C.weekendMorningBoost || C.weekendLunchBoost;
                    case Tur.Surpriz: return C.weekdayRandomBoosts;
                    case Tur.Haftalik: return C.weeklyChallenge;
                    case Tur.Aylik: return C.monthlyChallenge;
                    case Tur.OneCikarma: return RestoranReklam.I != null && RestoranReklam.I.seviye > 0;
                    default: return Abonelik.I != null && Abonelik.I.acik;
                }
            }

            static void Ayarla(Tur t, bool v)
            {
                switch (t)
                {
                    case Tur.Aksam: C.aksamPrimi = v; break;
                    case Tur.Ogle: C.oglePrimi = v; break;
                    case Tur.Hava: C.weatherBoost = v; break;
                    case Tur.HaftaSonu: C.weekendMorningBoost = v; C.weekendLunchBoost = v; break;
                    case Tur.Surpriz: C.weekdayRandomBoosts = v; break;
                    case Tur.Haftalik: C.weeklyChallenge = v; break;
                    case Tur.Aylik: C.monthlyChallenge = v; break;
                    case Tur.OneCikarma: RestoranReklam.I?.SeviyeAyarla(v ? 1 : 0); break;
                    case Tur.Abonelik: if (Abonelik.I != null && Abonelik.I.kuruldu) Abonelik.I.Ac(v); break;
                }
            }

            void KartYaz(Kart k)
            {
                bool var1 = true, kilit = false, acik = Acik(k.tur);
                string alt = "", d = "";
                switch (k.tur)
                {
                    case Tur.Aksam: alt = $"{C.aksamPrimiBas}–{C.aksamPrimiBit}"; d = Yuzde(C.aksamPrimiYuzde); break;
                    case Tur.Ogle: alt = $"{C.oglePrimiBas}–{C.oglePrimiBit}"; d = Yuzde(C.oglePrimiYuzde); break;
                    case Tur.Hava: alt = Dil.L("otomatik"); d = Yuzde(Mathf.Max(Mathf.Max(C.coldBoost, C.rainBoost), Mathf.Max(C.snowBoost, C.stormBoost))); break;
                    case Tur.HaftaSonu:
                        alt = C.weekendMorningBoost == C.weekendLunchBoost ? Dil.L("sabah, öğle") : C.weekendMorningBoost ? Dil.L("sabah") : Dil.L("öğle");
                        d = Yuzde(Mathf.Max(C.weekendMorningBoost || !C.weekendLunchBoost ? C.weekendMorningPercent : 0f, C.weekendLunchBoost ? C.weekendLunchPercent : 0f));
                        break;
                    case Tur.Surpriz: alt = Dil.F("günde {0}", C.weekdayBoostCount); d = Yuzde(C.weekdayMaxPercent); break;
                    case Tur.Haftalik: alt = Dil.F("{0} paket", C.weeklyTarget); d = Ft(C.weeklyReward); break;
                    case Tur.Aylik: alt = Dil.F("{0} paket", C.monthlyTarget); d = Ft(C.monthlyReward); break;
                    case Tur.OneCikarma:
                        var rk = RestoranReklam.I;
                        var1 = rk != null;
                        if (rk != null) { alt = RestoranReklam.SeviyeAdlari[rk.seviye]; d = KB.Isaretli(rk.seviye > 0 ? rk.TahminiGelir(rk.seviye) : 0L); }
                        break;
                    case Tur.Abonelik:
                        var ab = Abonelik.I;
                        var1 = ab != null;
                        if (ab != null) { kilit = !ab.kuruldu; alt = ab.kuruldu ? Dil.F("{0} üye", ab.Abone) : ab.Ad; d = kilit ? Ft(Abonelik.KurulumBedeli) : Ft(ab.aylikUcret); }
                        break;
                }
                U.Goster(k.kok, var1);
                if (!var1) return;
                k.kok.EnableInClassList("secili", k.tur == secili);
                k.kok.EnableInClassList("soluk", kilit && k.tur != secili);
                U.Goster(k.kilit, kilit);
                U.Goster(k.anahtar.kok, !kilit);
                k.anahtar.Yenile();
                U.Metin(k.alt, alt);
                U.Metin(k.deger, d);
                K.Ton(k.deger, acik ? "k-iyi" : "k-soluk");
            }

            // ================================================================== bugünün şeridi

            static readonly Color Saat = new Color32(255, 225, 154, 255), SaatSimdi = new Color32(255, 195, 31, 255), HavaRengi = new Color32(207, 224, 240, 255);

            void GunYaz()
            {
                var liste = C.TodayWindows();
                float hava = C.WeatherBoostPercent;
                int saat = GameClock.I.Hour;
                var sb = new System.Text.StringBuilder().Append(saat).Append('|').Append(hava);
                foreach (var w in liste) sb.Append('|').Append(w.startHour).Append('-').Append(w.endHour).Append(':').Append(w.percent);
                string imza = sb.ToString();
                if (imza != gunImza)
                {
                    gunImza = imza;
                    for (int i = gunSerit.childCount - 1; i >= 0; i--) if (gunSerit[i] != simdiCizgi) gunSerit.RemoveAt(i);
                    for (int h = 3; h < 24; h += 3) U.Gecirgen(gunSerit, "kmp-gun-tik").style.left = Length.Percent(h / 24f * 100f);
                    dilimler.Clear();
                    float enYuksek = 0f;
                    foreach (var w in liste)
                    {
                        bool su = saat >= w.startHour && saat < w.endHour;
                        if (su) enYuksek = Mathf.Max(enYuksek, w.percent);
                        Dilim(w.startHour, w.endHour, su ? SaatSimdi : Saat);
                        dilimler.Add(((w.startHour + w.endHour) / 2f, w.percent));
                    }
                    if (hava > 0f)
                    {
                        Dilim(saat, saat + 1, HavaRengi, "kmp-hava");
                        if (hava > enYuksek) dilimler.Add((saat + 0.5f, hava));   // saat primi daha yüksekse geçerli olan o
                    }
                    // Yüzdeler şeridin üstünde: dar dilimde de sığar; yan yana düşenler birbirini iter
                    gunYazi.Clear();
                    dilimler.Sort((a, b) => a.orta.CompareTo(b.orta));
                    float son = -9f;
                    foreach (var (orta, yuzde) in dilimler)
                    {
                        son = Mathf.Max(orta, son + 1.7f);
                        Etiket(gunYazi, son, Yuzde(yuzde));
                    }
                    simdiCizgi.BringToFront();
                }
                var x = Length.Percent(Mathf.Round((saat + GameClock.I.Minute / 60f) / 24f * 1000f) / 10f);
                if (simdiCizgi.style.left != x) simdiCizgi.style.left = x;
            }

            readonly List<(float orta, float yuzde)> dilimler = new List<(float, float)>();

            /// <summary>Şeridin üstünde ya da altında, saate ortalanmış yazı.</summary>
            static void Etiket(VisualElement ust, float saat, string metin, params string[] s)
            {
                var l = K.Yazi(ust, "", s);
                l.AddToClassList("kmp-gun-etiket");
                l.style.left = Length.Percent(saat / 24f * 100f);
                U.Metin(l, metin);
            }

            void Dilim(int bas0, int bit, Color c, string sinif = null)
            {
                var d = U.Gecirgen(gunSerit, "kmp-dilim");
                if (sinif != null) d.AddToClassList(sinif);
                d.style.left = Length.Percent(bas0 / 24f * 100f);
                d.style.width = Length.Percent((bit - bas0) / 24f * 100f);
                d.style.backgroundColor = c;
            }

            string GunIpucu()
            {
                if (C == null) return null;
                var l = C.TodayWindows();
                var sb = new System.Text.StringBuilder();
                foreach (var w in l) sb.Append(sb.Length > 0 ? "\n" : "").Append(w.TimeText).Append(" · ").Append(w.label).Append(" · ").Append(Yuzde(w.percent));
                if (C.WeatherBoostPercent > 0f) sb.Append(sb.Length > 0 ? "\n" : "").Append(Dil.L("hava boostu")).Append(" · ").Append(Yuzde(C.WeatherBoostPercent));
                return sb.Length > 0 ? Dil.Yuzde(sb.ToString()) : Dil.L("Bugün saat boostu yok.");
            }

            // ================================================================== sağ taraf

            protected override void Guncelle(bool agir)
            {
                if (C == null || WeatherSystem.I == null) return;
                if (agir) foreach (var k in kartlar) KartYaz(k);
                GunYaz();
                bool ab = Abonelik.I != null && Abonelik.I.kuruldu;
                if (kurulan != secili || kurulanAbonelik != ab) IcerikKur(ab);
                bool anahtar = secili != Tur.Abonelik || ab;
                U.Goster(basAnahtar.kok, anahtar);
                if (anahtar) basAnahtar.Yenile();
                foreach (var a in yenile) a();
                var e = EconomyManager.I;
                bugunGider.Ayarla(Ft(e.Today.boosts + e.Today.rewards));
                haftaGider.Ayarla(Ft(C.boostPaidThisWeek + C.rewardsPaidThisWeek));
                haftaGider.ipucu = Dil.F("Bu hafta haftalık hedef ödülü {0} ({1} kurye), ", Ft(C.rewardsPaidThisWeek), C.rewardsClaimedThisWeek) +
                                   Dil.F("bu ay aylık hedef ödülü {0} ({1} kurye).", Ft(C.rewardsPaidThisMonth), C.rewardsClaimedThisMonth);
            }

            void IcerikKur(bool abonelikVar)
            {
                kurulan = secili;
                kurulanAbonelik = abonelikVar;
                icerik.Clear();
                yenile.Clear();
                Kart k = null;
                foreach (var x in kartlar) if (x.tur == secili) k = x;
                string alt = "";
                switch (secili)
                {
                    case Tur.Aksam:
                    case Tur.Ogle:
                    {
                        bool aksam = secili == Tur.Aksam;
                        int h0 = aksam ? C.aksamPrimiBas : C.oglePrimiBas, h1 = aksam ? C.aksamPrimiBit : C.oglePrimiBit;
                        alt = Dil.F("her gün {0}–{1}", h0, h1);
                        soruMetni = Dil.L("Her gün aynı saatte kuryelere yüzde ek ödeme. Akşam yemeği (18–21) ve öğle (11–14) en çok siparişin geldiği, ") +
                                    Dil.L("kurye bulunamadığı için en çok iptalin olduğu saatler. Prim saatinde daha çok kurye çevrimiçi olur, teklif reddetmez ") +
                                    Dil.L("ve aynı anda +1 paket alır; kazancı artan kuryenin morali de yükselir. Diğer boostlarla toplanmaz, yüksek olan geçerli olur.");
                        Adim(null, Dil.L("kuryelere ek ödeme"), () => Yuzde(aksam ? C.aksamPrimiYuzde : C.oglePrimiYuzde), d =>
                        {
                            if (aksam) C.aksamPrimiYuzde = Yuzde5(C.aksamPrimiYuzde, d, 0.05f, 0.6f); else C.oglePrimiYuzde = Yuzde5(C.oglePrimiYuzde, d, 0.05f, 0.6f);
                        }, true);
                        var p = K.Kart(icerik, "kmp-pembe");
                        K.Yazi(p, Dil.L("Bugün bu saatte iptal"), "k-sar", "k-esnek");
                        var n = K.Yazi(p, "", "k-orta", "k-sabit", "k-ara");
                        yenile.Add(() =>
                        {
                            int t = 0;
                            if (OrderManager.I != null) for (int h = h0; h < h1; h++) t += OrderManager.I.cancelledByHour[h];
                            U.Metin(n, Dil.F("{0} sipariş", t));
                            K.Ton(n, t > 0 ? "k-kotu" : "k-iyi");
                        });
                        PrimEtkisi();
                        break;
                    }
                    case Tur.Hava:
                        alt = Dil.L("kötü havada kendiliğinden");
                        soruMetni = Dil.L("Kötü havada siparişler artar ama bisiklet, scooter ve motor kuryeleri dışarı çıkmaya daha az isteklidir ") +
                                    Dil.L("(yağmurluk ve kış montu bu isteksizliği azaltır, arabalılar etkilenmez). Hava boostu onları çevrimiçi çeker. ") +
                                    Dil.L("Saat boostuyla toplanmaz, hangisi yüksekse o geçerli olur. Müşteriden alınan kötü hava ücreti de bu masrafı kısmen karşılar.");
                        Adim(Dil.L("Soğuk"), null, () => Yuzde(C.coldBoost), d => C.coldBoost = Yuzde5(C.coldBoost, d, 0f, 0.6f));
                        Adim(Dil.L("Yağmur"), null, () => Yuzde(C.rainBoost), d => C.rainBoost = Yuzde5(C.rainBoost, d, 0f, 0.6f));
                        Adim(Dil.L("Kar"), null, () => Yuzde(C.snowBoost), d => C.snowBoost = Yuzde5(C.snowBoost, d, 0f, 0.6f));
                        Adim(Dil.L("Fırtına"), null, () => Yuzde(C.stormBoost), d => C.stormBoost = Yuzde5(C.stormBoost, d, 0f, 0.6f));
                        K.Cizgi(icerik);
                        Bilgi("yagmur", null, b => { U.Metin(b.ad, WeatherSystem.I.Name); b.Ayarla(Dil.F("sipariş ×{0:0.00}", WeatherSystem.I.DemandFactor)); });
                        Bilgi("kart", Dil.L("Kurye hava bonusu"), b => b.Ayarla(Ft(WeatherSystem.I.WeatherBonus)));
                        Bilgi("para", Dil.L("Müşteri hava ücreti"), b => b.Ayarla(Ft(WeatherSystem.I.CustomerSurcharge)));
                        break;
                    case Tur.HaftaSonu:
                        alt = Dil.L("cumartesi, pazar");
                        soruMetni = Dil.L("Kampanyalar şirketin kârından ödenir; müşterinin teslimat ücretine yansımaz. Boost saatinde çevrimdışı kuryeler ") +
                                    Dil.L("çevrimiçi olmaya daha istekli olur, kuryeler sipariş reddetmez ve aynı anda +1 paket alır.");
                        Ayar(Dil.F("Sabah {0}–{1}", C.weekendMorningStart, C.weekendMorningEnd), () => C.weekendMorningBoost, v => C.weekendMorningBoost = v);
                        Adim(null, null, () => Yuzde(C.weekendMorningPercent), d => C.weekendMorningPercent = Yuzde5(C.weekendMorningPercent, d, 0.05f, 0.6f));
                        Ayar(Dil.F("Öğle {0}–{1}", C.weekendLunchStart, C.weekendLunchEnd), () => C.weekendLunchBoost, v => C.weekendLunchBoost = v);
                        Adim(null, null, () => Yuzde(C.weekendLunchPercent), d => C.weekendLunchPercent = Yuzde5(C.weekendLunchPercent, d, 0.05f, 0.6f));
                        K.Cizgi(icerik);
                        PrimEtkisi();
                        break;
                    case Tur.Surpriz:
                        alt = Dil.L("hafta içi, saatini şirket seçer");
                        soruMetni = Dil.L("Hafta içi boost saatleri her gün yeniden belirlenir; değişiklikler ertesi gün geçerli olur.");
                        Adim(Dil.L("Günde kaç tane"), null, () => C.weekdayBoostCount.ToString(), d => C.weekdayBoostCount = Mathf.Clamp(C.weekdayBoostCount + d, 0, 4));
                        Adim(Dil.L("En yüksek"), null, () => Yuzde(C.weekdayMaxPercent), d => C.weekdayMaxPercent = Yuzde5(C.weekdayMaxPercent, d, 0.1f, 0.6f));
                        K.Cizgi(icerik);
                        PrimEtkisi();
                        break;
                    case Tur.Haftalik:
                    case Tur.Aylik:
                    {
                        bool hafta = secili == Tur.Haftalik;
                        alt = hafta ? Dil.L("her pazartesi sıfırlanır") : Dil.L("her ay başında sıfırlanır");
                        soruMetni = Dil.L("Hedefi tutturan her kurye bu ödülü alır. Ödül, o paketlerden kazandığın kârdan fazlaysa zarar edersin.");
                        Adim(Dil.L("Hedef paket"), null, () => (hafta ? C.weeklyTarget : C.monthlyTarget).ToString(), d =>
                        {
                            if (hafta) C.weeklyTarget = Mathf.Clamp(C.weeklyTarget + d * (C.weeklyTarget + d < 100 ? 10 : 20), 20, 400);
                            else C.monthlyTarget = Mathf.Clamp(C.monthlyTarget + d * (C.monthlyTarget + d < 200 ? 10 : 50), 50, 1000);
                        });
                        Adim(Dil.L("Ödül"), null, () => Ft(hafta ? C.weeklyReward : C.monthlyReward), d =>
                        {
                            int o = hafta ? C.weeklyReward : C.monthlyReward;
                            int adim = o + d < 10000 ? 1000 : o + d < 40000 ? 2000 : 10000;   // küçük ödülde 2,50 €, büyükte 25 €
                            o = Mathf.Clamp(o + d * adim, 0, hafta ? 100000 : 200000);
                            if (hafta) C.weeklyReward = o; else C.monthlyReward = o;
                        });
                        K.Cizgi(icerik);
                        var kar = Bilgi("grafik", null, null);
                        var odul = Bilgi("kupa", Dil.L("Kurye başına ödül"), null);
                        Bilgi("kart", Dil.L("Hedefi tutturan"), b => b.Ayarla((hafta ? C.rewardsClaimedThisWeek : C.rewardsClaimedThisMonth).ToString()));
                        var zarar = K.Yazi(icerik, Dil.L("Bu ödül, o paketlerden kazandığından fazla: hedefe ulaşan her kurye zarar ettirir."), "k-kotu", "k-sar");
                        yenile.Add(() =>
                        {
                            int hedef = hafta ? C.weeklyTarget : C.monthlyTarget, o = hafta ? C.weeklyReward : C.monthlyReward;
                            long hk = (long)(SiparisKari() * hedef);
                            U.Metin(kar.ad, Dil.F("{0} paketten kârın", hedef));
                            kar.Ayarla("~" + Ft(hk), "k-iyi");
                            odul.Ayarla(Ft(o), o > hk ? "k-kotu" : null);
                            U.Goster(zarar, o > hk);
                        });
                        break;
                    }
                    case Tur.OneCikarma:
                    {
                        alt = Dil.L("dükkanlar reklam için öder");
                        soruMetni = Dil.L("Sözleşmeli dükkanlar uygulamada öne çıkmak için satışlarının bir yüzdesini öder (Az %2,5 · Orta %4 · Yoğun %6); reklam alan dükkan daha çok sipariş alır. ") +
                                    Dil.L("Ama uygulama reklamla dolunca müşteri memnuniyeti düşer: her teslimatın puanı biraz azalır. ") +
                                    Dil.L("Reklamlar her gece yeniden dağıtılır, gelir o gece yazılır.");
                        var rk = RestoranReklam.I;
                        if (rk == null) break;
                        var s = K.Secenek(icerik, RestoranReklam.SeviyeAdlari, () => rk.seviye, v => { rk.SeviyeAyarla(v); Hemen(); });
                        s.kok.AddToClassList("kmp-secenek");
                        yenile.Add(s.Yenile);
                        Bilgi("para", Dil.L("Tahmini günlük gelir"), b => b.Ayarla(Ft(rk.TahminiGelir(Mathf.Max(1, rk.seviye))), rk.seviye > 0 ? "k-iyi" : "k-soluk"));
                        Bilgi("canta", Dil.L("Reklamlı dükkan"), b => b.Ayarla(Dil.F("sipariş +%{0}", 12 * Mathf.Max(1, rk.seviye)), rk.seviye > 0 ? "k-iyi" : "k-soluk"));
                        Bilgi("itibar", Dil.L("Teslimat puanı"), b => b.Ayarla(Dil.F("−{0:0.00} yıldız", RestoranReklam.CezaOf(Mathf.Max(1, rk.seviye))), rk.seviye > 0 ? "k-kotu" : "k-soluk"));
                        K.Cizgi(icerik);
                        Bilgi("dukkan", Dil.L("Dün"), b => b.Ayarla(Dil.F("{0} dükkan · {1}", rk.dunSponsor, Ft(rk.dunGelir))));
                        Bilgi("grafik", Dil.L("Toplam gelir"), b => b.Ayarla(Ft(rk.toplamGelir)));
                        break;
                    }
                    case Tur.Abonelik:
                        AbonelikKur(abonelikVar);
                        alt = Abonelik.I != null ? Abonelik.I.Ad : "";
                        break;
                }
                bas.Ayarla(k.simge, k.ad, alt);
            }

            void AbonelikKur(bool kurulu)
            {
                var ab = Abonelik.I;
                if (ab == null) return;
                soruMetni = Dil.F("Aylık üyelik. Üyeler {0} ve üstü sepette teslimat ücreti ödemez (o ücreti şirket karşılar), daha sık sipariş verir ve pahalı ", Ft(Abonelik.EnAzSepet)) +
                            Dil.L("teslimat ücreti yüzünden vazgeçmez. Üyelik ücreti her gece gelir olarak yazılır. Ücret düşükse çok üye olur ") +
                            Dil.L("ama teslimat ücretinden daha çok kaybedersin; yüksekse az üye olur. İtibar düşerse üyeler ayrılır.");
                if (!kurulu)
                {
                    Bilgi("itibar", Dil.L("Üyeler daha sık sipariş verir"), b => b.Ayarla(""));
                    Bilgi("para", Dil.L("Aylık üyelik ücreti"), b => b.Ayarla(Ft(ab.aylikUcret)));
                    Bilgi("canta", Dil.F("{0} üstü sepette teslimat", Ft(Abonelik.EnAzSepet)), b => b.Ayarla(Dil.L("ücretsiz")));
                    var al = K.Al(icerik, () => ui.AskConfirm(Dil.F("{0} kurulsun mu?", ab.Ad),
                        Dil.F("Uygulamaya aylık üyelik eklenir: {0} bir kez. Varsayılan ücret aylık {1}; ", Ft(Abonelik.KurulumBedeli), Ft(ab.aylikUcret)) +
                        Dil.F("sonra değiştirebilirsin. Serbest kasan {0}.", Ft(EconomyManager.I.FreeCash)),
                        Dil.F("Evet, kur ({0})", Ft(Abonelik.KurulumBedeli)), () => { ab.Kur(); Hemen(); }), true);
                    al.kok.AddToClassList("kmp-kur");
                    yenile.Add(() => al.Ayarla(Abonelik.KurulumBedeli, EconomyManager.I.FreeCash, null, Dil.L("Kur")));
                    return;
                }
                Adim(null, Dil.L("aylık ücret"), () => Ft(ab.aylikUcret), d => ab.aylikUcret = Mathf.Clamp(Mathf.RoundToInt(ab.aylikUcret / 100f + d) * 100, Abonelik.EnAzUcret, Abonelik.EnFazlaUcret), true);
                Bilgi("kart", Dil.L("Üye"), b => b.Ayarla(ab.acik ? Dil.F("{0} (hedef {1:0})", ab.Abone, ab.Hedef) : ab.Abone.ToString()));
                Bilgi("canta", Dil.L("Üyelerin siparişi"), b => b.Ayarla($"%{ab.AboneOrani * 100f:0} · ×{ab.SiparisCarpani:0.00}"));
                Bilgi("mutlu", Dil.L("Fiyat cazibesi"), b => b.Ayarla($"%{ab.Cazibe * 100f:0}"));
                K.Cizgi(icerik);
                Bilgi("para", Dil.L("Dün kalan"), b =>
                {
                    long net = ab.DunNetEtki;
                    b.Ayarla(KB.Isaretli(net), KB.ParaTonu(net));
                    b.ipucu = Dil.F("üyelik {0} + ek sipariş kârı {1} − karşılanan teslimat ücreti {2} ({3} sipariş) = {4}{5}", Ft(ab.dunGelir), Ft(ab.dunEkKar), Ft(ab.dunKarsilanan), ab.dunSiparis, net >= 0 ? "+" : "−", Ft(Math.Abs(net)));
                });
                Bilgi("grafik", Dil.L("Toplam üyelik geliri"), b => { b.Ayarla(Ft(ab.toplamGelir)); b.ipucu = Dil.F("Bugün {0} üye siparişi · toplam üyelik geliri {1}.", ab.bugunSiparis, Ft(ab.toplamGelir)); });
            }

            /// <summary>Son siparişlerin ortalama kârı (ödül karşılaştırması; eski pencereyle aynı hesap).</summary>
            static float SiparisKari()
            {
                int n = 0;
                long t = 0;
                if (OrderManager.I != null) foreach (var o in OrderManager.I.History) { t += o.Profit; n++; }
                return n > 0 ? t / (float)n : 300f;
            }

            void PrimEtkisi()
            {
                Bilgi("kart", Dil.L("Çevrimiçi kurye"), b => b.Ayarla(Dil.L("artar"), "k-iyi"));
                Bilgi("canta", Dil.L("Aynı anda"), b => b.Ayarla(Dil.L("+1 paket"), "k-iyi"));
                Bilgi("tik", Dil.L("Sipariş reddi"), b => b.Ayarla(Dil.L("yok"), "k-iyi"));
            }

            KB.BilgiP Bilgi(string simge, string ad, Action<KB.BilgiP> yaz)
            {
                var b = KB.Bilgi(icerik, simge, ad ?? "");
                if (yaz != null) yenile.Add(() => yaz(b));
                return b;
            }

            void Ayar(string ad, Func<bool> oku, Action<bool> yaz)
            {
                var a = KB.Ayar(icerik, ad, oku, v => { yaz(v); Hemen(); });
                yenile.Add(a.anahtar.Yenile);
            }

            /// <summary>− değer + satırı. ad verilirse solunda; buyuk: panelin ana ayarı.</summary>
            void Adim(string ad, string alt, Func<string> oku, Action<int> adim, bool buyuk = false)
            {
                var ust = icerik;
                if (ad != null)
                {
                    ust = K.Sira(icerik, "kmp-adim-satir");
                    K.Yazi(ust, ad, "k-sar", "k-esnek");
                }
                var a = K.Adim(ust, alt, () => Dil.Yuzde(oku()), d => { adim(d); Hemen(); });
                a.kok.AddToClassList(buyuk ? "kmp-adim-buyuk" : "kmp-adim");
                yenile.Add(a.Yenile);
            }
        }
    }
}
