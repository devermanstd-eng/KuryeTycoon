using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Krem arayüz: İşletme › Rakipler. Solda sen ve rakipler pay çubuğuyla (itibar, kurye, dükkan); üstte tek uyarı şeridi (satılık
    /// rakip, fiyat savaşı, rakibe alışan bölge, süren kriz), altta krizlerin durumu. Sağda müşterinin seni seçme nedeni (süre, geç
    /// kalan, hizmet gücü, talep) ve rakiplerin kızacağı pay. Tavır, teslimat, geçmiş haftalar satırların ipucunda.
    /// Ortak parçalar: KremBilesen.cs. Stil: Resources/UI/Arayuz/Krem/RakiplerKrem.uss.
    /// </summary>
    public partial class GameUI
    {
        static UiSekme RakiplerKremKur() => new RakiplerKrem();

        class RakiplerKrem : KremSekmeB
        {
            class Satir { public VisualElement kok, renk; public Label ad, alt, pay, itibar, kurye, dukkan; public K.CubukP cubuk; public string ipucu; }

            K.UyariP uyari;
            readonly List<K.UyariOge> uyarilar = new List<K.UyariOge>();
            Satir ben;
            readonly List<Satir> satirlar = new List<Satir>();
            VisualElement liste;
            Label krizSol, krizSag;
            K.SayiP sure, gec;
            KB.BilgiP hizmet, talep;
            Label esikAd, esikSol, esikSag;
            K.CubukP esik;
            K.AlP hizlan;
            Label hizlanAlt;

            protected override void Kur()
            {
                var (sol, sag) = K.IkiBolme(kok);
                uyari = K.UyariSeridi(sol);
                var kaydir = K.Kaydir(sol);
                liste = kaydir.contentContainer;
                ben = SatirKur(liste);
                ben.kok.AddToClassList("secili");
                var kriz = U.Tikla(K.Kart(sol, "k-serit", "soluk", "tiklanir", "rk-kriz"), () => ui.KremDokum(Dil.L("Krizler ve kalıcı kararlar"), KrizDokumu));
                K.Simge(kriz, "takvim", 28f, "k-serit-simge");
                krizSol = K.Yazi(kriz, "", "k-tek", "k-esnek");
                krizSag = K.Yazi(kriz, "", "k-soluk", "k-tek", "k-ara");

                var b = K.Sira(sag);
                K.Yazi(b, Dil.L("Müşteri neden seni seçsin?"), "k-orta", "k-sar", "k-esnek");
                K.Soru(b, () => Dil.L("Müşteri gözündeki hızın: 40 dk ortalama nötr, her dakika hızlı ≈ +%2, geç kalanlar düşürür. ") +
                                Dil.L("Paylaşılan dükkanlarda müşteriler daha hızlı olana geçer."));
                var s = K.Sayilar(sag);
                s.AddToClassList("rk-sayilar");
                sure = K.BuyukSayi(s, Dil.L("teslim süresi"));
                gec = K.BuyukSayi(s, Dil.L("geç kalan"));
                K.Cizgi(sag);
                hizmet = KB.Bilgi(sag, "grafik", Dil.L("Hizmet gücün"));
                talep = KB.Bilgi(sag, "canta", Dil.L("Şehrin talebi"), Dil.L("Hızlı ve dakik teslimat yaptıkça şehirde sipariş vermek isteyen insan sayısı artar."));
                var e = K.Kart(sag, "soluk", "rk-esik");
                esikAd = K.Yazi(e, "", "k-sar");
                esik = K.Cubuk(e);
                var ea = K.Sira(e, "pk-cubuk-alt");
                esikSol = K.Yazi(ea, "");
                esikSag = K.Yazi(ea, "");
                ui.Ipucu(e, () =>
                {
                    var rv = RivalCompany.I;
                    return rv == null ? null :
                        Dil.F("Rakiplerin sertliği pazar payına bağlı: %{0:0}'ten sonra tetikte (hamleler sıklaşır, yatırım ararlar), ", rv.TehditEsigi1 * 100f) +
                        Dil.F("%{0:0}'den sonra saldırıda (her hafta hamle, eğitimli kuryelerine %30 fazla teklif, münhasır dükkanlarına bile ", rv.TehditEsigi2 * 100f) +
                        Dil.L("teklif, fiyat savaşı en çok sipariş aldığın bölgede). Hamleler birkaç gün önceden sağ üstte görünür.");
                });
                sag = K.Altlik(sag);
                hizlan = K.Al(sag, () => ui.AgacAl(GelisimAgaci.Bul(UpgradeKind.Uygulama), () => { GameSounds.Play(Sfx.Iyi); Hemen(); }, () => { }), true);
                hizlan.yazi.AddToClassList("k-tek");
                hizlanAlt = K.Yazi(sag, "", "k-soluk", "k-sar", "kb-al-alt");
            }

            Satir SatirKur(VisualElement ust)
            {
                var r = new Satir { kok = K.Kart(ust, "rk-satir") };
                r.renk = U.Gecirgen(r.kok, "rk-renk");
                var g = K.Kolon(r.kok, "rk-ad");
                r.ad = K.Yazi(g, "", "k-orta", "k-tek");
                r.alt = K.Yazi(g, "", "k-soluk", "k-tek");
                r.cubuk = K.Cubuk(r.kok, "k-esnek");
                r.pay = K.Yazi(r.kok, "", "k-orta", "rk-pay");
                r.itibar = Olcu(r.kok, "itibar");
                r.kurye = Olcu(r.kok, "kart");
                r.dukkan = Olcu(r.kok, "dukkan");
                ui.Ipucu(r.kok, () => r.ipucu);
                return r;
            }

            static Label Olcu(VisualElement ust, string simge)
            {
                var s = K.SayiSimge(ust, simge, 23f);
                s.kok.AddToClassList("rk-olcu");
                return s.yazi;
            }

            void KrizDokumu(Yazici y)
            {
                y.Kucuk(Dil.L("Ara sıra kriz çıkar: kurye grevi, uygulama çökmesi, akaryakıt zammı, yazın sıcak dalgası, platform çalışanları yasası. ") +
                        Dil.L("Her birinde bir seçim yaparsın; sonucu günlerce ya da haftalarca sürer."));
                y.Bosluk(6);
                foreach (var m in CrisisManager.I.StatusText.Split('\n')) y.Yazi(m);
            }

            protected override void Guncelle(bool agir)
            {
                var rv = RivalCompany.I;
                if (!agir || rv == null) return;
                UyarilariTopla(rv);
                uyari.Ayarla(uyarilar);

                bool veri = rv.myDeliveriesLastWeek + rv.deliveriesLastWeek > 0;   // pay geçen haftanın teslimatından: ilk hafta bilinmez
                float enCok = 0.6f;
                foreach (var r in rv.Rakipler) enCok = Mathf.Max(enCok, rv.PayiOf(r));
                enCok = Mathf.Max(enCok, rv.MarketShare);
                float trend = rv.ShareTrend * 100f;
                int dukkan = 0;
                foreach (var d in CityMap.I.Shops) if (d.contracted && !d.own) dukkan++;
                Yaz(ben, CompanyProfile.Primary, Dil.L("Sen"), !veri ? Dil.L("ilk haftadan sonra") : Mathf.Abs(trend) < 0.05f ? Dil.L("geçen haftayla aynı") : Dil.F("geçen haftadan {0}{1:0.#} puan", trend > 0f ? "+" : "−", Mathf.Abs(trend)),
                    veri ? rv.MarketShare : -1f, enCok, CompanyProfile.Reputation, CourierManager.I.Couriers.Count, dukkan);
                if (rv.shareHistory.Count > 1)
                {
                    var hs = new System.Text.StringBuilder(Dil.L("Payın son haftalar: "));
                    for (int i = 0; i < rv.shareHistory.Count; i++) hs.Append(i > 0 ? " → " : "").Append($"%{rv.shareHistory[i] * 100f:0}");
                    ben.ipucu = Dil.Yuzde(hs.ToString());
                }
                while (satirlar.Count < rv.Rakipler.Count) satirlar.Add(SatirKur(liste));
                for (int i = 0; i < satirlar.Count; i++)
                {
                    bool v = i < rv.Rakipler.Count;
                    U.Goster(satirlar[i].kok, v);
                    if (!v) continue;
                    var r = rv.Rakipler[i];
                    satirlar[i].kok.EnableInClassList("soluk", r.satinAlindi);
                    Yaz(satirlar[i], r.renk, r.ad, RakipDurumu(rv, i), veri ? rv.PayiOf(r) : -1f, enCok, r.EffectiveReputation, r.couriers, rv.ShopCountOf(i));
                    satirlar[i].ipucu =
                        Dil.F("{0} · {1} · tavrı: {2}{3}\n", r.ad, r.Tanim, r.MoodText, (r.fundingRounds > 0 ? Dil.F(" · yatırım turu {0}", r.fundingRounds) : "")) +
                        Dil.F("~{0} teslimat/hafta · ~{1:0} dk, %{2:0} geç (×{3:0.00})", r.deliveriesLastWeek, r.avgMinutes, r.lateRate * 100f, r.Service) +
                        (r.marketingDays > 0 ? Dil.F("\nReklam atağı: {0} gün daha müşterilere daha iyi görünüyor (*).", r.marketingDays) : "");
                }

                if (CrisisManager.I != null)
                {
                    // StatusText'in son üç satırı hep aynı: kurye modeli, sunucu, sonraki krizin en erken günü
                    var p = CrisisManager.I.StatusText.Split('\n');
                    U.Metin(krizSol, p[p.Length - 1]);
                    U.Metin(krizSag, p.Length >= 3 ? p[p.Length - 3] : "");
                }

                sure.Ayarla(Dil.F("{0:0} dk", rv.myAvgMinutes), rv.myAvgMinutes > 45f ? "k-kotu" : rv.myAvgMinutes <= 35f ? "k-iyi" : null);
                gec.Ayarla($"%{rv.myLateRate * 100f:0}", rv.myLateRate > 0.2f ? "k-kotu" : rv.myLateRate <= 0.1f ? "k-iyi" : null);
                float h = rv.MyService, t = rv.ServiceDemandFactor;
                hizmet.Ayarla($"×{h:0.00}", h < 0.97f ? "k-kotu" : h > 1.03f ? "k-iyi" : null);
                talep.Ayarla($"×{t:0.00}", t < 0.97f ? "k-kotu" : t > 1.03f ? "k-iyi" : null);
                int sev = rv.TehditSeviyesi;
                float sinir = sev == 0 ? rv.TehditEsigi1 : rv.TehditEsigi2;
                U.Metin(esikAd, sev == 0 ? Dil.F("%{0:0} payda rakipler kızar", sinir * 100f) : sev == 1 ? Dil.F("Rakipler tetikte; %{0:0} payda saldırırlar", sinir * 100f) : Dil.L("Rakipler saldırıda: sık hamle bekle"));
                esik.Ayarla(veri ? rv.MarketShare / Mathf.Max(0.01f, sinir) : 0f, sev >= 2 ? K.Kirmizi : sev == 1 ? K.Turuncu : K.Sari);
                U.Metin(esikSol, veri ? $"%{rv.MarketShare * 100f:0}" : "–");
                U.Metin(esikSag, $"%{sinir * 100f:0}");

                // Hızlanmanın en kısa yolu: kurye uygulamasının sıradaki seviyesi (ağaçta açıksa)
                var up = UpgradeManager.I;
                int bedel = up.NextCost(UpgradeKind.Uygulama);
                bool var1 = bedel > 0 && !up.IsLocked(UpgradeKind.Uygulama);
                U.Goster(hizlan.kok, var1);
                U.Goster(hizlanAlt, var1);
                if (!var1) return;
                var def = UpgradeManager.Def(UpgradeKind.Uygulama);
                hizlan.Ayarla(bedel, EconomyManager.I.FreeCash, null, def.name);
                U.Metin(hizlanAlt, KB.IlkParca(def.effect(up.Level(UpgradeKind.Uygulama) + 1)));
            }

            static void Yaz(Satir r, Color renk, string ad, string alt, float pay, float enCok, float itibar, int kurye, int dukkan)
            {
                renk.a = 1f;
                U.Zemin(r.renk, renk);
                U.Metin(r.ad, ad);
                U.Metin(r.alt, alt);
                r.cubuk.Ayarla(pay / enCok, renk);
                U.Metin(r.pay, pay < 0f ? "–" : $"%{pay * 100f:0}");   // eksi: veri yok
                K.Ton(r.pay, pay < 0f ? "k-soluk" : null);
                U.Metin(r.itibar, itibar.ToString("0.0", Dil.Kultur));
                U.Metin(r.kurye, kurye.ToString());
                U.Metin(r.dukkan, dukkan.ToString());
            }

            static string RakipDurumu(RivalCompany rv, int i)
            {
                var r = rv.Rakipler[i];
                if (r.satinAlindi) return Dil.L("satın aldın");
                if (rv.priceWarDays > 0 && rv.warOwner == i) return Dil.F("fiyat kırıyor · {0} gün", rv.priceWarDays);
                if (r.marketingDays > 0) return Dil.F("reklam veriyor · {0} gün", r.marketingDays);
                int gecen = GameClock.I.Day - r.yatirimGunu;
                if (gecen >= 0 && gecen < 21) return Dil.F("yatırım aldı · {0} gün", 21 - gecen);
                return r.MoodText;
            }

            void UyarilariTopla(RivalCompany rv)
            {
                uyarilar.Clear();
                var e = EconomyManager.I;
                if (rv.SatilikAcik)
                {
                    int ri = rv.satilikRakip;
                    var r = rv.RakipAt(ri);
                    long b = rv.SatinAlmaBedeli(ri);
                    bool yeter = e.FreeCash >= b;
                    uyarilar.Add(new K.UyariOge
                    {
                        simge = "el", metin = Dil.F("{0} satılık · {1} gün", r.ad, rv.SatilikKalanGun) + (yeter ? "" : " · " + Dil.F("{0} eksik", Ft(b - e.FreeCash))), dugme = Dil.F("Satın al · {0}", Ft(b)),
                        tik = yeter ? (Action)(() => ui.AskConfirm(Dil.F("{0} satın al", r.ad), Dil.F("{0} {1} karşılığında satın alınsın mı? Şehirden çekilir; ", r.ad, Ft(b)) +
                                                   Dil.F("sözleşmesiz dükkanları sana geçer. Serbest kasan: {0}.", Ft(EconomyManager.I.FreeCash)),
                                                   Dil.F("Evet, satın al ({0})", Ft(b)), () => { rv.SatinAl(ri); Hemen(); })) : null,
                    });
                }
                if (rv.priceWarDays > 0 && rv.warDistrict > 0)
                {
                    var o = rv.RakipAt(rv.warOwner);
                    uyarilar.Add(new K.UyariOge
                    {
                        metin = Dil.F("{0} fiyat kırıyor: {1} siparişleri −%{2:0}, {3} gün", o != null ? o.ad : Dil.L("Rakip"), CityMap.DistrictNames[rv.warDistrict], (1f - rv.warFactor) * 100f, rv.priceWarDays) +
                                (rv.savasGormezden ? "." + Dil.L(" Karşılık vermedin: savaş bitince müşterilerin bir kısmı rakipte kalacak.") : ""),
                    });
                }
                if (CrisisManager.I != null)
                    foreach (var c in CrisisManager.I.Effects)
                        uyarilar.Add(new K.UyariOge { metin = Dil.F("{0} · {1} gün daha", c.title, CrisisManager.I.DaysLeft(c)), dugme = Dil.L("Ayrıntı"), tik = () => ui.KremDokum(Dil.L("Krizler ve kalıcı kararlar"), KrizDokumu) });
                for (int b = 1; b < rv.bolgeSadakat.Length; b++)
                {
                    float sad = rv.bolgeSadakat[b];
                    if (sad >= 0.995f) continue;
                    int bolge = b;
                    bool ol = rv.GeriKazanabilirMi(b);
                    uyarilar.Add(new K.UyariOge
                    {
                        simge = "bayrak", metin = Dil.F("{0} müşterisinin %{1:0}'i rakipte", CityMap.DistrictNames[b], (1f - sad) * 100f), dugme = Dil.F("Geri kazan · {0}", Ft(rv.GeriKazanmaBedeli)),
                        tik = !ol ? null : (Action)(() => ui.AskConfirm(Dil.L("Geri kazanma kampanyası"),
                            Dil.F("{0} bölgesinde indirim kuponu ve reklam kampanyası yapılsın mı? Rakibe alışan müşterilerin yarısı ", CityMap.DistrictNames[bolge]) +
                            Dil.F("hemen geri döner (sadakat %{0:0} → %{1:0}). ", rv.bolgeSadakat[bolge] * 100f, (rv.bolgeSadakat[bolge] + (1f - rv.bolgeSadakat[bolge]) * 0.5f) * 100f) +
                            Dil.F("Bedel {0}. {1} günde bir yapılabilir.", Ft(rv.GeriKazanmaBedeli), RivalCompany.GeriKazanmaBekleme),
                            Dil.L("Evet, kampanya yap"), () => { rv.GeriKazan(bolge); Hemen(); })),
                    });
                }
            }
        }
    }
}
