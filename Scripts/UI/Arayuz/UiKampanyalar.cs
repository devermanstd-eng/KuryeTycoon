using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>
    /// Kampanyalar penceresi (UI Toolkit, Yazıcı ile; eski IMGUI DrawCampaigns yerine). u281: her kampanya türü kapalı bölüm,
    /// başlığında açık olanlar; ayarlar kısa satırlı.
    /// Üstte bu haftanın kampanya giderleri sayı kutularında; bugünün boostları tabloda; kötü hava, hafta sonu, hafta içi boostları ve
    /// haftalık/aylık hedef ödülü: kapalı olanın kaydırıcıları gizli (pencere kısa kalır). Hedef ödülü kârla karşılaştırılır.
    /// </summary>
    public partial class GameUI
    {
        class UiKampanyalar : UiSekme
        {
            Yazici y;

            protected override void Kur() { y = new Yazici(ui, kok); }

            static float Yuzde5(float v) => Mathf.Round(v * 20f) / 20f;   // %5 adımlar
            static string Yuzde(float v) => $"%{v * 100f:0}";

            public override void Yenile()
            {
                var camp = CampaignManager.I;
                var clock = GameClock.I;
                var eco = EconomyManager.I;
                var wx = WeatherSystem.I;
                if (camp == null || clock == null || eco == null || wx == null) return;
                y.Basla();

                // u281: önce sayılar ve bugünün boostları; her kampanya türü kapalı bir bölüm (başlığında açık olanlar ve yüzdeleri),
                // açıklamalar ? rozetlerinde, ayarlar "kalın ad + kısa satır + kutu" satırları
                y.Bolum(Dil.L("Kampanyalar"),
                        Dil.L("Boost saatinde kuryeler daha çok çevrimiçi olur ve sipariş reddetmez. Bedeli kârından ödenir.") + "\n\n" +
                        Dil.L("Kampanyalar şirketin kârından ödenir; müşterinin teslimat ücretine yansımaz. Boost saatinde çevrimdışı kuryeler ") +
                        Dil.L("çevrimiçi olmaya daha istekli olur, kuryeler sipariş reddetmez ve aynı anda +1 paket alır."));

                var aktif = camp.ActiveWindow;
                y.KutularBasla();
                y.Kutu(Dil.L("Şu an"), aktif != null ? Yuzde(aktif.percent) : camp.WeatherBoostPercent > 0f ? Yuzde(camp.WeatherBoostPercent) : Dil.L("boost yok"),
                       aktif != null ? aktif.label : camp.WeatherBoostPercent > 0f ? Dil.L("hava boostu") : null, aktif != null || camp.WeatherBoostPercent > 0f ? U.Iyi : (Color?)null);
                y.Kutu(Dil.L("Bugünkü gider"), Ft(eco.Today.boosts + eco.Today.rewards), Dil.L("boost + ödül"));
                y.Kutu(Dil.L("Bu hafta boost"), Ft(camp.boostPaidThisWeek), Dil.F("{0}. hafta", clock.WeekOfMonth));
                y.Kutu(Dil.L("Hedef ödülleri"), Ft(camp.rewardsPaidThisWeek + camp.rewardsPaidThisMonth),
                       Dil.F("hafta {0} · ay {1} kurye", camp.rewardsClaimedThisWeek, camp.rewardsClaimedThisMonth), null,
                       Dil.F("Bu hafta haftalık hedef ödülü {0} ({1} kurye), ", Ft(camp.rewardsPaidThisWeek), camp.rewardsClaimedThisWeek) +
                       Dil.F("bu ay aylık hedef ödülü {0} ({1} kurye).", Ft(camp.rewardsPaidThisMonth), camp.rewardsClaimedThisMonth));
                y.KutularBitir();

                // Bugünün boostları
                y.Bolum(Dil.F("Bugünün boostları · {0}{1}", clock.DayName, (clock.IsWeekend ? Dil.L(" (hafta sonu)") : "")));
                var bugun = camp.TodayWindows();
                if (bugun.Count == 0) y.Yazi(Dil.L("Bugün saat boostu yok."), "bos-durum");
                foreach (var w in bugun)
                {
                    bool su = aktif != null && w.startHour == aktif.startHour && w.percent == aktif.percent;
                    bool bitti = clock.Hour >= w.endHour;
                    y.Tablo(new[] { $"{w.TimeText} · {w.label}", Yuzde(w.percent), su ? Dil.L("şu an") : bitti ? Dil.L("bitti") : "" }, false,
                            su ? U.Iyi : bitti ? U.Soluk : UITheme.AccentCizgi,
                            new Color?[] { bitti ? U.Soluk : (Color?)null, null, su ? U.Iyi : U.Soluk });
                }

                int ornek = 0;
                long toplam = 0;
                foreach (var o in OrderManager.I.History) { toplam += o.Profit; ornek++; }
                float ortKar = ornek > 0 ? toplam / (float)ornek : 300f;

                y.Bolum(Dil.L("Ayarlar"));
                YogunSaat(camp);
                Abonelik_(camp);
                KotuHava(camp, wx);
                HaftaSonu(camp);
                HaftaIci(camp);
                Hedef(Dil.L("Haftalık hedef ödülü"), "kamp-hafta", Dil.L("her Pazartesi sıfırlanır"), camp.weeklyChallenge, v => camp.weeklyChallenge = v,
                      camp.weeklyTarget, 20, 400, v => camp.weeklyTarget = v, camp.weeklyReward, 100000, v => camp.weeklyReward = v, ortKar);
                Hedef(Dil.L("Aylık hedef ödülü"), "kamp-ay", Dil.L("her ayın başında sıfırlanır"), camp.monthlyChallenge, v => camp.monthlyChallenge = v,
                      camp.monthlyTarget, 50, 1000, v => camp.monthlyTarget = v, camp.monthlyReward, 200000, v => camp.monthlyReward = v, ortKar);
                y.Bitir();
            }

            /// <summary>Başlıktaki kısa özet: açık olanlar "ad %x" virgülle; hiçbiri açık değilse "kapalı".</summary>
            static string Ozet(params (bool acik, string metin)[] ogeler)
            {
                var l = new System.Collections.Generic.List<string>();
                foreach (var o in ogeler) if (o.acik) l.Add(o.metin);
                return l.Count > 0 ? string.Join(" · ", l) : Dil.L("kapalı");
            }

            void YogunSaat(CampaignManager camp)
            {
                int[] iptalSaat = OrderManager.I != null ? OrderManager.I.cancelledByHour : null;
                int aksamIptal = 0, ogleIptal = 0;
                if (iptalSaat != null) { for (int h = 18; h < 21; h++) aksamIptal += iptalSaat[h]; for (int h = 11; h < 14; h++) ogleIptal += iptalSaat[h]; }
                string sag = Ozet((camp.aksamPrimi, Dil.F("akşam {0}", Yuzde(camp.aksamPrimiYuzde))), (camp.oglePrimi, Dil.F("öğle {0}", Yuzde(camp.oglePrimiYuzde))));
                if (y.KatlanirBasla("kamp-yogun", Dil.L("Yoğun saat primi (her gün)"), sag,
                        Dil.L("Her gün aynı saatte kuryelere yüzde ek ödeme. Akşam yemeği (18–21) ve öğle (11–14) en çok siparişin geldiği, ") +
                        Dil.L("kurye bulunamadığı için en çok iptalin olduğu saatler. Prim saatinde daha çok kurye çevrimiçi olur, teklif reddetmez ") +
                        Dil.L("ve aynı anda +1 paket alır; kazancı artan kuryenin morali de yükselir. Diğer boostlarla toplanmaz, yüksek olan geçerli olur.")))
                {
                    y.AyarOnay(Dil.L("Akşam primi"), Dil.F("{0:00}:00–{1:00}:00 · bugün {2} iptal", camp.aksamPrimiBas, camp.aksamPrimiBit, aksamIptal), camp.aksamPrimi, v => camp.aksamPrimi = v);
                    if (camp.aksamPrimi)
                        y.Kaydirici(Dil.L("Akşam"), camp.aksamPrimiYuzde, 0.05f, 0.6f, Yuzde(camp.aksamPrimiYuzde), v => camp.aksamPrimiYuzde = Yuzde5(v));
                    y.AyarOnay(Dil.L("Öğle primi"), Dil.F("{0:00}:00–{1:00}:00 · bugün {2} iptal", camp.oglePrimiBas, camp.oglePrimiBit, ogleIptal), camp.oglePrimi, v => camp.oglePrimi = v);
                    if (camp.oglePrimi)
                        y.Kaydirici(Dil.L("Öğle"), camp.oglePrimiYuzde, 0.05f, 0.6f, Yuzde(camp.oglePrimiYuzde), v => camp.oglePrimiYuzde = Yuzde5(v));
                }
                y.KatlanirBitir();
            }

            void Abonelik_(CampaignManager camp)
            {
                var ab = Abonelik.I;
                if (ab == null) return;
                string sag = !ab.kuruldu ? Dil.L("kurulmadı") : ab.acik ? Dil.F("{0} üye", ab.Abone) : Dil.L("kapalı");
                if (y.KatlanirBasla("kamp-abonelik", Dil.F("Abonelik: {0}", ab.Ad), sag,
                        Dil.F("Aylık üyelik. Üyeler {0} ve üstü sepette teslimat ücreti ödemez (o ücreti şirket karşılar), daha sık sipariş verir ve pahalı ", Ft(Abonelik.EnAzSepet)) +
                        Dil.L("teslimat ücreti yüzünden vazgeçmez. Üyelik ücreti her gece gelir olarak yazılır. Ücret düşükse çok üye olur ") +
                        Dil.L("ama teslimat ücretinden daha çok kaybedersin; yüksekse az üye olur. İtibar düşerse üyeler ayrılır.")))
                {
                    if (!ab.kuruldu)
                    {
                        y.Dugme(Dil.F("Üyelik sistemini kur — {0}", Ft(Abonelik.KurulumBedeli)), () => ui.AskConfirm(Dil.F("{0} kurulsun mu?", ab.Ad),
                                Dil.F("Uygulamaya aylık üyelik eklenir: {0} bir kez. Varsayılan ücret aylık {1}; ", Ft(Abonelik.KurulumBedeli), Ft(ab.aylikUcret)) +
                                Dil.F("sonra değiştirebilirsin. Serbest kasan {0}.", Ft(EconomyManager.I.FreeCash)),
                                Dil.F("Evet, kur ({0})", Ft(Abonelik.KurulumBedeli)), () => ab.Kur()),
                                EconomyManager.I.FreeCash >= Abonelik.KurulumBedeli, "kucuk-dg");
                    }
                    else
                    {
                        y.AyarOnay(Dil.F("{0} açık", ab.Ad), Dil.F("{0} ve üstü sepette teslimat bedava", Ft(Abonelik.EnAzSepet)), ab.acik, v => ab.Ac(v));
                        if (ab.acik)
                        {
                            y.Kaydirici(Dil.L("Aylık ücret"), ab.aylikUcret, Abonelik.EnAzUcret, Abonelik.EnFazlaUcret, Ft(ab.aylikUcret),
                                        v => ab.aylikUcret = Mathf.Clamp(Mathf.RoundToInt(v / 10f) * 10, Abonelik.EnAzUcret, Abonelik.EnFazlaUcret));
                            long net = ab.DunNetEtki;
                            y.HapSatirBasla();
                            y.Hap(Dil.F("{0} üye · hedef {1:0}", ab.Abone, ab.Hedef), null, Dil.F("siparişlerin %{0:0}'i üyelerden", ab.AboneOrani * 100f));
                            y.Hap(Dil.F("cazibe %{0:0}", ab.Cazibe * 100f), null, Dil.F("%{0:0} · sipariş ×{1:0.00}", ab.Cazibe * 100f, ab.SiparisCarpani));
                            y.Hap(Dil.F("dün {0}{1}", (net >= 0 ? "+" : "−"), Ft(System.Math.Abs(net))), net >= 0 ? "iyi" : "kotu",
                                  Dil.F("üyelik {0} + ek sipariş kârı {1} − karşılanan teslimat ücreti {2} ({3} sipariş) = {4}{5}", Ft(ab.dunGelir), Ft(ab.dunEkKar), Ft(ab.dunKarsilanan), ab.dunSiparis, (net >= 0 ? "+" : "−"), Ft(System.Math.Abs(net))) +
                                  "\n" + Dil.F("Bugün {0} üye siparişi · toplam üyelik geliri {1}.", ab.bugunSiparis, Ft(ab.toplamGelir)));
                            y.HapSatirBitir();
                        }
                    }
                }
                y.KatlanirBitir();
            }

            void KotuHava(CampaignManager camp, WeatherSystem wx)
            {
                string sag = camp.weatherBoost ? (camp.WeatherBoostPercent > 0f ? Dil.F("şu an {0}", Yuzde(camp.WeatherBoostPercent)) : Dil.L("açık")) : Dil.L("kapalı");
                if (y.KatlanirBasla("kamp-hava", Dil.L("Kötü hava boostu (otomatik)"), sag,
                        Dil.L("Kötü havada siparişler artar ama bisiklet, scooter ve motor kuryeleri dışarı çıkmaya daha az isteklidir ") +
                        Dil.L("(yağmurluk ve kış montu bu isteksizliği azaltır, arabalılar etkilenmez). Hava boostu onları çevrimiçi çeker. ") +
                        Dil.L("Saat boostuyla toplanmaz, hangisi yüksekse o geçerli olur. Müşteriden alınan kötü hava ücreti de bu masrafı kısmen karşılar.")))
                {
                    y.AyarOnay(Dil.L("Kötü havada otomatik boost"), Dil.F("şu an {0} · sipariş ×{1:0.00}", wx.Name, wx.DemandFactor), camp.weatherBoost, v => camp.weatherBoost = v);
                    if (camp.weatherBoost)
                    {
                        y.Kaydirici(Dil.L("Soğuk"), camp.coldBoost, 0f, 0.6f, Yuzde(camp.coldBoost), v => camp.coldBoost = Yuzde5(v));
                        y.Kaydirici(Dil.L("Yağmur"), camp.rainBoost, 0f, 0.6f, Yuzde(camp.rainBoost), v => camp.rainBoost = Yuzde5(v));
                        y.Kaydirici(Dil.L("Kar"), camp.snowBoost, 0f, 0.6f, Yuzde(camp.snowBoost), v => camp.snowBoost = Yuzde5(v));
                        y.Kaydirici(Dil.L("Fırtına"), camp.stormBoost, 0f, 0.6f, Yuzde(camp.stormBoost), v => camp.stormBoost = Yuzde5(v));
                    }
                    y.HapSatirBasla();
                    y.Hap(Dil.F("kurye bonusu {0}", Ft(wx.WeatherBonus)));
                    y.Hap(Dil.F("müşteri ücreti {0}", Ft(wx.CustomerSurcharge)));
                    y.HapSatirBitir();
                }
                y.KatlanirBitir();
            }

            void HaftaSonu(CampaignManager camp)
            {
                string sag = Ozet((camp.weekendMorningBoost, Dil.F("sabah {0}", Yuzde(camp.weekendMorningPercent))),
                                  (camp.weekendLunchBoost, Dil.F("öğle {0}", Yuzde(camp.weekendLunchPercent))));
                if (y.KatlanirBasla("kamp-haftasonu", Dil.L("Hafta sonu boostları"), sag))
                {
                    y.AyarOnay(Dil.L("Sabah"), Dil.F("{0:00}:00–{1:00}:00 · sipariş az", camp.weekendMorningStart, camp.weekendMorningEnd), camp.weekendMorningBoost, v => camp.weekendMorningBoost = v);
                    if (camp.weekendMorningBoost)
                        y.Kaydirici(Dil.L("Sabah"), camp.weekendMorningPercent, 0.05f, 0.6f, Yuzde(camp.weekendMorningPercent), v => camp.weekendMorningPercent = Yuzde5(v));
                    y.AyarOnay(Dil.L("Öğle"), $"{camp.weekendLunchStart:00}:00–{camp.weekendLunchEnd:00}:00", camp.weekendLunchBoost, v => camp.weekendLunchBoost = v);
                    if (camp.weekendLunchBoost)
                        y.Kaydirici(Dil.L("Öğle"), camp.weekendLunchPercent, 0.05f, 0.6f, Yuzde(camp.weekendLunchPercent), v => camp.weekendLunchPercent = Yuzde5(v));
                }
                y.KatlanirBitir();
            }

            void HaftaIci(CampaignManager camp)
            {
                string sag = camp.weekdayRandomBoosts ? Dil.F("günde {0} · en çok {1}", camp.weekdayBoostCount, Yuzde(camp.weekdayMaxPercent)) : Dil.L("kapalı");
                if (y.KatlanirBasla("kamp-haftaici", Dil.L("Hafta içi rastgele boostlar"), sag,
                        Dil.L("Hafta içi boost saatleri her gün yeniden belirlenir; değişiklikler ertesi gün geçerli olur.")))
                {
                    y.AyarOnay(Dil.L("Gün içine serpiştirilmiş boostlar"), Dil.L("değişiklik ertesi gün geçerli"), camp.weekdayRandomBoosts, v => camp.weekdayRandomBoosts = v);
                    if (camp.weekdayRandomBoosts)
                    {
                        y.Kaydirici(Dil.L("Günde kaç tane"), camp.weekdayBoostCount, 0, 4, camp.weekdayBoostCount.ToString(), v => camp.weekdayBoostCount = Mathf.RoundToInt(v));
                        y.Kaydirici(Dil.L("En yüksek"), camp.weekdayMaxPercent, 0.1f, 0.6f, Yuzde(camp.weekdayMaxPercent), v => camp.weekdayMaxPercent = Yuzde5(v));
                    }
                }
                y.KatlanirBitir();
            }

            /// <summary>Haftalık / aylık hedef ödülü: ödül, o paketlerden kazanılan kârla karşılaştırılır; zararlıysa bölüm kapalıyken de uyarı.</summary>
            void Hedef(string baslik, string anahtar, string alt, bool acik, System.Action<bool> acYaz, int hedef, int hedefMin, int hedefMax,
                       System.Action<int> hedefYaz, int odul, int odulMax, System.Action<int> odulYaz, float ortKar)
            {
                long hedefKari = (long)(ortKar * hedef);
                bool zarar = acik && odul > hedefKari;
                if (y.KatlanirBasla(anahtar, baslik, acik ? Dil.F("{0} paket → {1}", hedef, Ft(odul)) : Dil.L("kapalı")))
                {
                    y.AyarOnay(Dil.L("Açık"), alt, acik, acYaz);
                    if (acik)
                    {
                        y.Kaydirici(Dil.L("Hedef paket"), hedef, hedefMin, hedefMax, hedef.ToString(), v => hedefYaz(Mathf.RoundToInt(v / 10f) * 10));
                        y.Kaydirici(Dil.L("Ödül"), odul, 0, odulMax, Ft(odul), v => odulYaz(Mathf.RoundToInt(v / 1000f) * 1000));
                        y.HapSatirBasla();
                        y.Hap(Dil.F("paket başı ~{0} kâr", Ft((long)ortKar)));
                        y.Hap(Dil.F("hedef kârı ≈ {0}", Ft(hedefKari)), zarar ? "uyari" : null,
                              Dil.F("Sipariş başı ~{0} kâr → {1} paket ≈ {2} kâr · ödül {3}", Ft((long)ortKar), hedef, Ft(hedefKari), Ft(odul)));
                        y.HapSatirBitir();
                    }
                }
                y.KatlanirBitir();
                if (zarar)
                {
                    y.Uyari(Dil.F("{0}: ödül kârdan fazla", baslik));
                    y.Yardim(Dil.L("Bu ödül, o paketlerden kazandığından fazla: hedefe ulaşan her kurye zarar ettirir."));
                }
            }
        }
    }
}
