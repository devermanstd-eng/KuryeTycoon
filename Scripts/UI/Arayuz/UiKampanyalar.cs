using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>
    /// Kampanyalar penceresi (UI Toolkit, Yazıcı ile; eski IMGUI DrawCampaigns yerine).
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

                y.Yazi(Dil.L("Boost saatinde kuryeler daha çok çevrimiçi olur ve sipariş reddetmez. Bedeli kârından ödenir."));
                y.Yardim(Dil.L("Kampanyalar şirketin kârından ödenir; müşterinin teslimat ücretine yansımaz. Boost saatinde çevrimdışı kuryeler ") +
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
                if (bugun.Count == 0) y.Kucuk(Dil.L("Bugün saat boostu yok."));
                foreach (var w in bugun)
                {
                    bool su = aktif != null && w.startHour == aktif.startHour && w.percent == aktif.percent;
                    bool bitti = clock.Hour >= w.endHour;
                    y.Tablo(new[] { $"{w.TimeText} · {w.label}", Yuzde(w.percent), su ? Dil.L("şu an") : bitti ? "bitti" : "" }, false,
                            su ? U.Iyi : bitti ? U.Soluk : UITheme.Accent,
                            new Color?[] { bitti ? U.Soluk : (Color?)null, null, su ? U.Iyi : U.Soluk });
                }

                // Yoğun saat primi: her gün aynı saatte (oyuncunun planı)
                y.Bolum(Dil.L("Yoğun saat primi (her gün)"),
                        Dil.L("Her gün aynı saatte kuryelere yüzde ek ödeme. Akşam yemeği (18–21) ve öğle (11–14) en çok siparişin geldiği, ") +
                        Dil.L("kurye bulunamadığı için en çok iptalin olduğu saatler. Prim saatinde daha çok kurye çevrimiçi olur, teklif reddetmez ") +
                        Dil.L("ve aynı anda +1 paket alır; kazancı artan kuryenin morali de yükselir. Diğer boostlarla toplanmaz, yüksek olan geçerli olur."));
                int[] iptalSaat = OrderManager.I != null ? OrderManager.I.cancelledByHour : null;
                int aksamIptal = 0, ogleIptal = 0;
                if (iptalSaat != null) { for (int h = 18; h < 21; h++) aksamIptal += iptalSaat[h]; for (int h = 11; h < 14; h++) ogleIptal += iptalSaat[h]; }
                y.Onay(Dil.F("Akşam primi {0:00}:00–{1:00}:00", camp.aksamPrimiBas, camp.aksamPrimiBit), camp.aksamPrimi, v => camp.aksamPrimi = v);
                if (camp.aksamPrimi)
                    y.Kaydirici(Dil.L("Akşam"), camp.aksamPrimiYuzde, 0.05f, 0.6f, Yuzde(camp.aksamPrimiYuzde), v => camp.aksamPrimiYuzde = Yuzde5(v));
                y.Onay(Dil.F("Öğle primi {0:00}:00–{1:00}:00", camp.oglePrimiBas, camp.oglePrimiBit), camp.oglePrimi, v => camp.oglePrimi = v);
                if (camp.oglePrimi)
                    y.Kaydirici(Dil.L("Öğle"), camp.oglePrimiYuzde, 0.05f, 0.6f, Yuzde(camp.oglePrimiYuzde), v => camp.oglePrimiYuzde = Yuzde5(v));
                if (iptalSaat != null)
                    y.Kucuk(Dil.F("Bugün iptaller: akşam (18–21) {0}, öğle (11–14) {1}.", aksamIptal, ogleIptal));

                // Abonelik (Wolt+ benzeri aylık üyelik)
                var ab = Abonelik.I;
                if (ab != null)
                {
                    y.Bolum(Dil.F("Abonelik: {0}", ab.Ad),
                            Dil.F("Aylık üyelik. Üyeler {0} ve üstü sepette teslimat ücreti ödemez (o ücreti şirket karşılar), daha sık sipariş verir ve pahalı ", Ft(Abonelik.EnAzSepet)) +
                            Dil.L("teslimat ücreti yüzünden vazgeçmez. Üyelik ücreti her gece gelir olarak yazılır. Ücret düşükse çok üye olur ") +
                            Dil.L("ama teslimat ücretinden daha çok kaybedersin; yüksekse az üye olur. İtibar düşerse üyeler ayrılır."));
                    if (!ab.kuruldu)
                    {
                        y.Kucuk(Dil.F("Önce uygulamaya üyelik sistemi kurulmalı ({0}, bir kez).", Ft(Abonelik.KurulumBedeli)));
                        y.Dugme(Dil.F("Üyelik sistemini kur — {0}", Ft(Abonelik.KurulumBedeli)), () => ui.AskConfirm(Dil.F("{0} kurulsun mu?", ab.Ad),
                                Dil.F("Uygulamaya aylık üyelik eklenir: {0} bir kez. Varsayılan ücret aylık {1}; ", Ft(Abonelik.KurulumBedeli), Ft(ab.aylikUcret)) +
                                Dil.F("sonra değiştirebilirsin. Serbest kasan {0}.", Ft(EconomyManager.I.FreeCash)),
                                Dil.F("Evet, kur ({0})", Ft(Abonelik.KurulumBedeli)), () => ab.Kur()),
                                EconomyManager.I.FreeCash >= Abonelik.KurulumBedeli, "kucuk-dg");
                    }
                    else
                    {
                        y.Onay(Dil.F("{0} açık", ab.Ad), ab.acik, v => ab.Ac(v));
                        if (ab.acik)
                        {
                            y.Kaydirici(Dil.L("Aylık ücret"), ab.aylikUcret, Abonelik.EnAzUcret, Abonelik.EnFazlaUcret, Ft(ab.aylikUcret),
                                        v => ab.aylikUcret = Mathf.Clamp(Mathf.RoundToInt(v / 10f) * 10, Abonelik.EnAzUcret, Abonelik.EnFazlaUcret));
                            y.KV(Dil.L("Üye"), Dil.F("{0} (hedef {1:0}) · siparişlerin %{2:0}'i üyelerden", ab.Abone, ab.Hedef, ab.AboneOrani * 100f));
                            y.KV(Dil.L("Fiyat cazibesi"), Dil.F("%{0:0} · sipariş ×{1:0.00}", ab.Cazibe * 100f, ab.SiparisCarpani));
                            long net = ab.DunNetEtki;
                            y.KV(Dil.L("Dün"), Dil.F("üyelik {0} + ek sipariş kârı {1} − karşılanan teslimat ücreti {2} ({3} sipariş) = {4}{5}", Ft(ab.dunGelir), Ft(ab.dunEkKar), Ft(ab.dunKarsilanan), ab.dunSiparis, (net >= 0 ? "+" : "−"), Ft(System.Math.Abs(net))),
                                 net >= 0 ? (Color?)null : U.Kotu);
                            y.Kucuk(Dil.F("Bugün {0} üye siparişi · toplam üyelik geliri {1}.", ab.bugunSiparis, Ft(ab.toplamGelir)));
                        }
                    }
                }

                // Kötü hava
                y.Bolum(Dil.L("Kötü hava boostu (otomatik)"),
                        Dil.L("Kötü havada siparişler artar ama bisiklet, scooter ve motor kuryeleri dışarı çıkmaya daha az isteklidir ") +
                        Dil.L("(yağmurluk ve kış montu bu isteksizliği azaltır, arabalılar etkilenmez). Hava boostu onları çevrimiçi çeker. ") +
                        Dil.L("Saat boostuyla toplanmaz, hangisi yüksekse o geçerli olur. Müşteriden alınan kötü hava ücreti de bu masrafı kısmen karşılar."));
                y.Onay(Dil.L("Kötü havada otomatik boost"), camp.weatherBoost, v => camp.weatherBoost = v);
                if (camp.weatherBoost)
                {
                    y.Kaydirici(Dil.L("Soğuk"), camp.coldBoost, 0f, 0.6f, Yuzde(camp.coldBoost), v => camp.coldBoost = Yuzde5(v));
                    y.Kaydirici(Dil.L("Yağmur"), camp.rainBoost, 0f, 0.6f, Yuzde(camp.rainBoost), v => camp.rainBoost = Yuzde5(v));
                    y.Kaydirici(Dil.L("Kar"), camp.snowBoost, 0f, 0.6f, Yuzde(camp.snowBoost), v => camp.snowBoost = Yuzde5(v));
                    y.Kaydirici(Dil.L("Fırtına"), camp.stormBoost, 0f, 0.6f, Yuzde(camp.stormBoost), v => camp.stormBoost = Yuzde5(v));
                }
                y.KV(Dil.F("Şu an: {0}", wx.Name), Dil.F("sipariş ×{0:0.00} · boost {1}", wx.DemandFactor, Yuzde(camp.WeatherBoostPercent)));
                y.KV(Dil.L("Kurye hava bonusu / müşteri hava ücreti"), $"{Ft(wx.WeatherBonus)} / {Ft(wx.CustomerSurcharge)}");

                // Hafta sonu
                y.Bolum(Dil.L("Hafta sonu boostları"));
                y.Onay(Dil.F("Sabah {0:00}:00–{1:00}:00 (sipariş az olduğu için)", camp.weekendMorningStart, camp.weekendMorningEnd), camp.weekendMorningBoost, v => camp.weekendMorningBoost = v);
                if (camp.weekendMorningBoost)
                    y.Kaydirici(Dil.L("Sabah"), camp.weekendMorningPercent, 0.05f, 0.6f, Yuzde(camp.weekendMorningPercent), v => camp.weekendMorningPercent = Yuzde5(v));
                y.Onay(Dil.F("Öğle {0:00}:00–{1:00}:00", camp.weekendLunchStart, camp.weekendLunchEnd), camp.weekendLunchBoost, v => camp.weekendLunchBoost = v);
                if (camp.weekendLunchBoost)
                    y.Kaydirici(Dil.L("Öğle"), camp.weekendLunchPercent, 0.05f, 0.6f, Yuzde(camp.weekendLunchPercent), v => camp.weekendLunchPercent = Yuzde5(v));

                // Hafta içi
                y.Bolum(Dil.L("Hafta içi rastgele boostlar"), Dil.L("Hafta içi boost saatleri her gün yeniden belirlenir; değişiklikler ertesi gün geçerli olur."));
                y.Onay(Dil.L("Gün içine serpiştirilmiş boostlar"), camp.weekdayRandomBoosts, v => camp.weekdayRandomBoosts = v);
                if (camp.weekdayRandomBoosts)
                {
                    y.Kaydirici(Dil.L("Günde kaç tane"), camp.weekdayBoostCount, 0, 4, camp.weekdayBoostCount.ToString(), v => camp.weekdayBoostCount = Mathf.RoundToInt(v));
                    y.Kaydirici(Dil.L("En yüksek"), camp.weekdayMaxPercent, 0.1f, 0.6f, Yuzde(camp.weekdayMaxPercent), v => camp.weekdayMaxPercent = Yuzde5(v));
                }

                // Hedef ödülleri: ödül, o paketlerden kazanılan kârla karşılaştırılır
                int ornek = 0;
                long toplam = 0;
                foreach (var o in OrderManager.I.History) { toplam += o.Profit; ornek++; }
                float ortKar = ornek > 0 ? toplam / (float)ornek : 300f;

                y.Bolum(Dil.L("Haftalık hedef ödülü"));
                y.Onay(Dil.L("Haftalık hedef açık (her Pazartesi sıfırlanır)"), camp.weeklyChallenge, v => camp.weeklyChallenge = v);
                if (camp.weeklyChallenge)
                {
                    y.Kaydirici(Dil.L("Hedef paket"), camp.weeklyTarget, 20, 400, camp.weeklyTarget.ToString(), v => camp.weeklyTarget = Mathf.RoundToInt(v / 10f) * 10);
                    y.Kaydirici(Dil.L("Ödül"), camp.weeklyReward, 0, 100000, Ft(camp.weeklyReward), v => camp.weeklyReward = Mathf.RoundToInt(v / 1000f) * 1000);
                    OdulKontrol(ortKar, camp.weeklyTarget, camp.weeklyReward);
                }

                y.Bolum(Dil.L("Aylık hedef ödülü"));
                y.Onay(Dil.L("Aylık hedef açık (her ayın başında sıfırlanır)"), camp.monthlyChallenge, v => camp.monthlyChallenge = v);
                if (camp.monthlyChallenge)
                {
                    y.Kaydirici(Dil.L("Hedef paket"), camp.monthlyTarget, 50, 1000, camp.monthlyTarget.ToString(), v => camp.monthlyTarget = Mathf.RoundToInt(v / 10f) * 10);
                    y.Kaydirici(Dil.L("Ödül"), camp.monthlyReward, 0, 200000, Ft(camp.monthlyReward), v => camp.monthlyReward = Mathf.RoundToInt(v / 1000f) * 1000);
                    OdulKontrol(ortKar, camp.monthlyTarget, camp.monthlyReward);
                }
                y.Bitir();
            }

            void OdulKontrol(float ortKar, int hedef, int odul)
            {
                long hedefKari = (long)(ortKar * hedef);
                y.Yazi(Dil.F("Sipariş başı ~{0} kâr → {1} paket ≈ {2} kâr · ödül {3}", Ft((long)ortKar), hedef, Ft(hedefKari), Ft(odul)),
                       odul > hedefKari ? Dil.L("kucuk uyari-renk") : Dil.L("kucuk soluk"));
                if (odul > hedefKari) y.Uyari(Dil.L("Bu ödül, o paketlerden kazandığından fazla: hedefe ulaşan her kurye zarar ettirir."));
            }
        }
    }
}
