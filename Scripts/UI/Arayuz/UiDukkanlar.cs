using System.Collections.Generic;
using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>
    /// Dükkanlar penceresi (UI Toolkit, Yazıcı ile). Üstte (kaymaz) dükkan filtresi; altta bölge açma, rakipler, krizler ve
    /// dükkan kartları. Sade: rakipler sayı kutuları ve "sen + rakipler" tablosuyla (pay, itibar, kurye, dükkan yan yana);
    /// her dükkan tek satır başlık + kararın sayıları (bu ay sipariş ve farkı, komisyon, payın); tıklayınca ayrıntı açılır.
    /// Uzun açıklamalar "?" ve satır ipuçlarında.
    /// </summary>
    public partial class GameUI
    {
        class UiDukkanlar : UiSekme
        {
            Yazici y;
            U.Secenekler filtre;
            int filtreNo;   // 0 hepsi, 1 sözleşmeli, 2 sözleşme yok, 3 kilitli
            readonly HashSet<Shop> acik = new HashSet<Shop>();
            readonly List<Shop> liste = new List<Shop>();

            protected override void Kur()
            {
                var ust = Ust();
                filtre = U.SecenekEkle(ust, new[] { Dil.L("Hepsi"), Dil.L("Sözleşmeli"), Dil.L("Sözleşme yok"), Dil.L("Kilitli") }, () => filtreNo, v => filtreNo = v);
                filtre.kok.style.marginTop = 2;
                filtre.kok.style.marginBottom = 8;
                y = new Yazici(ui, kok);
            }

            public override void Yenile()
            {
                var map = CityMap.I;
                var rv = RivalCompany.I;
                if (map == null || GameClock.I == null || EconomyManager.I == null) return;
                filtre.Yenile();
                y.Basla();

                // u281: önce sayılar; rakip, reklam ve kriz ayrıntıları katlanır bölümlerde, uzun açıklamalar ? rozetlerinde
                int sozlesmeli = 0, acikDukkan = 0;
                foreach (var d in map.Shops)
                {
                    if (d.own) continue;
                    if (map.IsUnlocked(d.tile)) acikDukkan++;
                    if (d.contracted) sozlesmeli++;
                }
                var rk = RestoranReklam.I;
                y.KutularBasla();
                y.Kutu(Dil.L("Bölge"), $"{map.UnlockLevel}/{map.MaxLevel}", CityMap.DistrictNames[map.UnlockLevel]);
                y.Kutu(Dil.L("Sözleşmeli"), sozlesmeli.ToString(), Dil.F("{0} açık dükkandan", acikDukkan));
                if (rv != null)
                {
                    int sev = rv.TehditSeviyesi;
                    float trend = rv.ShareTrend * 100f;
                    y.Kutu(Dil.L("Pazar payın"), $"%{rv.MarketShare * 100f:0}", Dil.F("{0}{1:0.0} puan (hafta)", (trend >= 0f ? "+" : "−"), Mathf.Abs(trend)),
                           sev >= 2 ? U.Kotu : (Color?)null,
                           Dil.F("Eşikler: %{0:0} tetikte, %{1:0} saldırıda.", rv.TehditEsigi1 * 100f, rv.TehditEsigi2 * 100f),
                           trend > 0.05f ? U.Iyi : trend < -0.05f ? U.Kotu : (Color?)null);
                }
                if (rk != null && rk.seviye > 0) y.Kutu(Dil.L("Reklam geliri"), Ft(rk.dunGelir), Dil.L("dün"));
                y.KutularBitir();

                if (map.UnlockLevel < map.MaxLevel)
                {
                    int sonraki = map.UnlockLevel + 1;
                    long bedel = CityMap.BolgeBedeli(sonraki);
                    string ad = CityMap.DistrictNames[sonraki];
                    y.Dugme(Dil.F("{0} bölgesini aç — {1}", ad, Ft(bedel)), () => ui.AskConfirm(Dil.L("Yeni bölge aç"),
                        Dil.F("{0} {1} karşılığında açılsın mı? ", ad, Ft(bedel)) +
                        Dil.F("Serbest kasan: {0}. Bölge açmak geri alınamaz.", Ft(EconomyManager.I.FreeCash)),
                        Dil.F("Evet, aç ({0})", Ft(bedel)), () => map.TryUnlockNext()));
                }

                // Süren krizler ve fiyat savaşı: bölümler kapalıyken de görünsün (tek satır, ayrıntı rozette)
                var kriz = CrisisManager.I;
                if (kriz != null)
                    foreach (var e in kriz.Effects)
                    {
                        y.Uyari(Dil.F("{0}: {1} gün", e.title, kriz.DaysLeft(e)));
                        y.Yardim(CrisisManager.EffectText(e));
                    }
                if (rv != null && rv.priceWarDays > 0 && rv.warDistrict > 0)
                {
                    y.Uyari(Dil.F("Fiyat savaşı: {0}, {1} gün", CityMap.DistrictNames[rv.warDistrict], rv.priceWarDays));
                    y.Yardim(Dil.F("Fiyat savaşı: {0} {1} bölgesinde ", (rv.RakipAt(rv.warOwner) != null ? rv.RakipAt(rv.warOwner).ad : "rakip"), CityMap.DistrictNames[rv.warDistrict]) +
                             Dil.F("{0} gün daha ücret kırıyor (oradaki siparişler −%{1:0}).", rv.priceWarDays, (1f - rv.warFactor) * 100f) +
                             (rv.savasGormezden ? Dil.L(" Karşılık vermedin: savaş bitince müşterilerin bir kısmı rakipte kalacak.") : ""));
                }

                if (rv != null) Rakipler(rv);
                if (rk != null) Reklamlar(rk);
                if (kriz != null) Krizler(kriz);

                // Dükkanlar: filtreye göre (kendi marketin Market penceresinde)
                liste.Clear();
                foreach (var d in map.Shops)
                {
                    if (d.own) continue;
                    bool kilitli = !map.IsUnlocked(d.tile);
                    bool uy = filtreNo == 0 || (filtreNo == 1 && d.contracted) || (filtreNo == 2 && !d.contracted && !kilitli) || (filtreNo == 3 && kilitli);
                    if (uy) liste.Add(d);
                }
                y.Bolum(Dil.F("Dükkanlar ({0})", liste.Count));
                if (liste.Count == 0) y.Yazi(Dil.L("Bu filtrede dükkan yok."), "bos-durum");
                foreach (var d in liste)
                {
                    y.KartBasla();
                    bool ac = acik.Contains(d);
                    var dukkan = d;
                    DukkanBasligi(d, rv, ac, () => { if (!acik.Remove(dukkan)) acik.Add(dukkan); });
                    if (ac) ui.UiDukkanAyrinti(y, d, rv);
                    y.KartBitir();
                }
                y.Bitir();
            }

            /// <summary>u281: restoran reklamları: seviye seçimi + kısa haplar (kapalı bölüm, başlıkta seviye).</summary>
            void Reklamlar(RestoranReklam rk)
            {
                if (y.KatlanirBasla("dukkan-reklam", Dil.L("Restoran reklamları"), RestoranReklam.SeviyeAdlari[rk.seviye],
                        Dil.L("Sözleşmeli dükkanlar uygulamada öne çıkmak için satışlarının bir yüzdesini öder (Az %2,5 · Orta %4 · Yoğun %6); reklam alan dükkan daha çok sipariş alır. ") +
                        Dil.L("Ama uygulama reklamla dolunca müşteri memnuniyeti düşer: her teslimatın puanı biraz azalır. ") +
                        Dil.L("Reklamlar her gece yeniden dağıtılır, gelir o gece yazılır.")))
                {
                    y.Secim(RestoranReklam.SeviyeAdlari, rk.seviye, v => rk.SeviyeAyarla(v));
                    int lv = Mathf.Max(1, rk.seviye);
                    y.HapSatirBasla();
                    y.Hap(Dil.F("günlük ~{0}", Ft(rk.TahminiGelir(lv))), null,
                          rk.seviye > 0 ? Dil.F("Dün {0} dükkan reklam aldı: {1}. Toplam reklam geliri {2}.", rk.dunSponsor, Ft(rk.dunGelir), Ft(rk.toplamGelir)) : null);
                    y.Hap(Dil.F("talep +%{0}", 12 * lv));
                    y.Hap(Dil.F("her teslimat −{0:0.00} yıldız", RestoranReklam.CezaOf(lv)), "uyari");
                    y.HapSatirBitir();
                }
                y.KatlanirBitir();
            }

            /// <summary>u281: krizler ve kalıcı kararlar (kapalı bölüm): durum satırları.</summary>
            void Krizler(CrisisManager kriz)
            {
                if (y.KatlanirBasla("dukkan-kriz", Dil.L("Krizler ve kalıcı kararlar"), kriz.Effects.Count > 0 ? Dil.F("{0} sürüyor", kriz.Effects.Count) : null,
                        Dil.L("Ara sıra kriz çıkar: kurye grevi, uygulama çökmesi, akaryakıt zammı, yazın sıcak dalgası, platform çalışanları yasası. ") +
                        Dil.L("Her birinde bir seçim yaparsın; sonucu günlerce ya da haftalarca sürer.")))
                {
                    foreach (var satir in kriz.StatusText.Split('\n')) y.Kucuk(satir);
                }
                y.KatlanirBitir();
            }

            void DukkanBasligi(Shop s, RivalCompany rv, bool ac, System.Action tik)
            {
                var map = CityMap.I;
                string durum;
                Color? renk;
                bool kilitli = !map.IsUnlocked(s.tile);
                // u283: sağda tek kelimelik durum (memnuniyet ve sadakat açılınca çubuklarda); altındaki özet satırı yalnız kapalıyken
                if (kilitli) { durum = Dil.L("Kilitli"); renk = U.Soluk; }
                else if (s.exclusive) { durum = Dil.L("Münhasır"); renk = U.Iyi; }
                else if (s.contracted)
                {
                    bool zayif = DukkanSagligi.Zayif(s);
                    durum = zayif ? DukkanSagligi.Durum(s) : Dil.L("Sözleşmeli");
                    renk = s.satisfaction < 40f || zayif ? U.Uyari : U.Iyi;
                }
                else if (DukkanSagligi.Kapali(s)) { durum = Dil.L("Kapandı"); renk = U.Kotu; }
                else if (GameClock.I.Day < s.resignBlockedUntil) { durum = Dil.L("Ayrıldı"); renk = U.Kotu; }
                else { durum = Dil.F("Sözleşme yok · {0}", Ft(s.def.contractCost)); renk = null; }
                y.AcilirBaslik(s.Name, durum, renk, ac, tik);
                if (ac) return;
                if (kilitli)
                    y.Kucuk(Dil.F("{0} bölgesinde · komisyon %{1:0.#}", CityMap.DistrictNames[s.def.unlockLevel], s.def.commission * 100f));
                else if (!s.contracted)
                    y.Kucuk(Dil.F("Komisyon %{0:0.#} · sepet {1}–{2} · hazırlık ~{3:0} dk", s.Commission * 100f, Ft(s.def.basketMin), Ft(s.def.basketMax), s.def.prepMinutes));
                else
                {
                    int fark = s.monthOrders - s.lastMonthOrders;
                    string pay = s.rivalContracted && !s.exclusive && rv != null ? Dil.F(" · payın %{0:0}", rv.MyFraction(s) * 100f) : "";
                    y.Kucuk(Dil.F("Bu ay {0} sipariş", s.monthOrders) + (s.lastMonthOrders > 0 ? Dil.F(" ({0}{1} geçen aya göre)", (fark >= 0 ? "+" : "−"), Mathf.Abs(fark)) : "") +
                            Dil.F(" · komisyon %{0:0.#} · memnuniyet {1:0}", s.Commission * 100f, s.satisfaction) + pay);
                }
            }

            void Rakipler(RivalCompany rv)
            {
                int sev = rv.TehditSeviyesi;
                // u281: kapalı bölüm (başlıkta tehdit seviyesi); pazar payı yukarıdaki kutuda
                bool ac = y.KatlanirBasla("dukkan-rakip", Dil.F("Rakipler ({0})", rv.Rakipler.Count), RivalCompany.SeviyeAdlari[sev],
                        Dil.L("Bir dükkanla birden çok platform çalışabilir: siparişler itibar, kurye sayısı ve teslimat hızına göre paylaşılır. ") +
                        Dil.L("Münhasır dükkanlarda rakip yok. Sözleşmeler 6 ayda bir yenilenir; memnuniyet düşükse bir rakip araya girer. ") +
                        Dil.L("Moralsiz kuryelerini de ayartabilirler.\n\n") +
                        Dil.F("Rakiplerin sertliği pazar payına bağlı: %{0:0}'ten sonra tetikte (hamleler sıklaşır, yatırım ararlar), ", rv.TehditEsigi1 * 100f) +
                        Dil.F("%{0:0}'den sonra saldırıda (her hafta hamle, eğitimli kuryelerine %30 fazla teklif, münhasır dükkanlarına bile ", rv.TehditEsigi2 * 100f) +
                        Dil.L("teklif, fiyat savaşı en çok sipariş aldığın bölgede). Hamleler birkaç gün önceden sağ üstte görünür."));
                if (ac)
                {
                    y.KutularBasla();
                    y.Kutu(Dil.L("Hizmetin"), $"×{rv.MyService:0.00}", Dil.F("{0:0} dk · %{1:0} geç", rv.myAvgMinutes, rv.myLateRate * 100f), null,
                           Dil.L("Müşteri gözündeki hızın: 40 dk ortalama nötr, her dakika hızlı ≈ +%2, geç kalanlar düşürür. ") +
                           Dil.L("Paylaşılan dükkanlarda müşteriler daha hızlı olana geçer."));
                    y.Kutu(Dil.L("Toplam talep"), $"×{rv.ServiceDemandFactor:0.00}", Dil.L("hizmete göre"), null,
                           Dil.L("Hızlı ve dakik teslimat yaptıkça şehirde sipariş vermek isteyen insan sayısı artar."));
                    y.KutularBitir();

                    // Sen ve rakipler yan yana: farklar tek bakışta (rakibin ayrıntısı satırın ipucunda)
                    y.KartBasla("kapsama-tablo");
                    y.Tablo(new[] { Dil.L("Platform"), Dil.L("Pay"), Dil.L("İtibar"), Dil.L("Kurye"), Dil.L("Dükkan") }, true);
                    int benimDukkan = 0;
                    foreach (var d in CityMap.I.Shops) if (d.contracted && !d.own) benimDukkan++;
                    string gecmis = null;
                    if (rv.shareHistory.Count > 1)
                    {
                        var hs = new System.Text.StringBuilder(Dil.L("Payın son haftalar: "));
                        for (int i = 0; i < rv.shareHistory.Count; i++) hs.Append(i > 0 ? " → " : "").Append($"%{rv.shareHistory[i] * 100f:0}");
                        gecmis = hs.ToString();
                    }
                    y.Tablo(new[] { Dil.L("Sen"), $"%{rv.MarketShare * 100f:0}", $"{CompanyProfile.Reputation:0.0}",
                                    CourierManager.I.Couriers.Count.ToString(), benimDukkan.ToString() }, false, UITheme.AccentCizgi, null, gecmis);
                    for (int ri = 0; ri < rv.Rakipler.Count; ri++)
                    {
                        var r = rv.Rakipler[ri];
                        string itibar = r.marketingDays > 0 ? $"{r.EffectiveReputation:0.0}*" : $"{r.reputation:0.0}";
                        y.Tablo(new[] { r.ad, $"%{rv.PayiOf(r) * 100f:0}", itibar, r.couriers.ToString(), rv.ShopCountOf(ri).ToString() }, false, r.renk,
                                new Color?[] { null, null, r.marketingDays > 0 ? U.Uyari : (Color?)null, null, null },
                                Dil.F("{0} · {1} · tavrı: {2}{3}\n", r.ad, r.Tanim, r.MoodText, (r.fundingRounds > 0 ? Dil.F(" · yatırım turu {0}", r.fundingRounds) : "")) +
                                Dil.F("~{0} teslimat/hafta · ~{1:0} dk, %{2:0} geç (×{3:0.00})", r.deliveriesLastWeek, r.avgMinutes, r.lateRate * 100f, r.Service) +
                                (r.marketingDays > 0 ? Dil.F("\nReklam atağı: {0} gün daha müşterilere daha iyi görünüyor (*).", r.marketingDays) : ""));
                    }
                    y.KartBitir();
                }
                y.KatlanirBitir();

                // Bölge sadakati: görmezden gelinen eski fiyat savaşlarının kalıcı izi (kalıcı kayıp: bölüm kapalıyken de görünür)
                for (int b = 1; b < rv.bolgeSadakat.Length; b++)
                {
                    float sad = rv.bolgeSadakat[b];
                    if (sad >= 0.995f) continue;
                    int bolge = b;
                    y.Cubuk(Dil.F("{0} sadakati", CityMap.DistrictNames[b]), sad, sad < 0.85f ? U.Kotu : U.Uyari, Dil.F("%{0:0} · siparişler −%{1:0}", sad * 100f, (1f - sad) * 100f));
                    y.Dugme(Dil.F("Geri kazan — {0}", Ft(rv.GeriKazanmaBedeli)), () => ui.AskConfirm(Dil.L("Geri kazanma kampanyası"),
                            Dil.F("{0} bölgesinde indirim kuponu ve reklam kampanyası yapılsın mı? Rakibe alışan müşterilerin yarısı ", CityMap.DistrictNames[bolge]) +
                            Dil.F("hemen geri döner (sadakat %{0:0} → %{1:0}). ", rv.bolgeSadakat[bolge] * 100f, (rv.bolgeSadakat[bolge] + (1f - rv.bolgeSadakat[bolge]) * 0.5f) * 100f) +
                            Dil.F("Bedel {0}. {1} günde bir yapılabilir.", Ft(rv.GeriKazanmaBedeli), RivalCompany.GeriKazanmaBekleme),
                            Dil.L("Evet, kampanya yap"), () => rv.GeriKazan(bolge)), rv.GeriKazanabilirMi(b), "kucuk-dg");
                }
            }
        }

        /// <summary>
        /// Dükkanın ayrıntısı ve sözleşme işlemleri (Yazıcı ile; IMGUI'deki DrawShopCard'ın başlıksız hali).
        /// Önce kararın sayıları kutularda (sipariş ve farkı, komisyon, payın, sözleşmenin kalanı), sonra memnuniyet ve işlemler.
        /// Haritadaki bina kartı UI Toolkit'e taşınınca o da bunu kullanır.
        /// </summary>
        /// <summary>Ortaklık seviyesi: seviye, sipariş çarpanı, sonraki dönüm noktası ve seviye atlama düğmeleri (u68).</summary>
        void UiDukkanSeviyesi(Yazici y, Shop s)
        {
            if (!DukkanSeviyesi.Acik) return;   // u283: kilitliyken dükkan ayrıntısının hap satırında ("ortaklık kilitli", açıklama ipucunda)
            var shop = s;
            int lv = s.seviye;
            int donum = DukkanSeviyesi.SonrakiDonum(lv);
            long bedel = DukkanSeviyesi.Bedel(s);
            long serbest = EconomyManager.I.FreeCash;
            float dolu = Mathf.Clamp01(lv / (float)donum);
            var m = BolgeMudurleri.I != null ? BolgeMudurleri.I.MuduruOf(CityMap.RegionOf(s.tile)) : null;
            y.Cubuk(Dil.L("Ortaklık"), dolu, U.Iyi, Dil.F("{0}. seviye · sipariş ×{1:0.00}", lv, DukkanSeviyesi.Carpan(lv)));
            // u281: dönüm noktası ve müdür açıklaması ? rozetinde
            y.Yardim(Dil.F("Sonraki dönüm noktası {0}. seviye ({1} seviye kaldı): siparişler ×{2:0.#}. ", donum, donum - lv, DukkanSeviyesi.DonumCarpani) +
                     Dil.F("Her seviye +%{0:0}.", DukkanSeviyesi.SeviyeBasiTalep * 100f) +
                     (m != null && m.otoYatirim ? "\n\n" + Dil.F("Bölge müdürün {0} her sabah serbest kasanın %{1}'ine kadarını bu bölgenin dükkanlarına yatırıyor.", m.ad, m.yatirimYuzde) : ""));
            y.SatirBasla();
            y.Dugme(Dil.F("Seviye atla — {0}", Ft(bedel)), () => DukkanSeviyesi.SeviyeAtla(shop), serbest >= bedel, "kucuk-dg");
            int n = DukkanSeviyesi.AlinabilirSeviye(s, donum - lv, serbest, out long toplam);
            if (n > 1)
                y.Dugme(Dil.F("{0} seviye — {1}", n, Ft(toplam)), () =>
                {
                    for (int i = 0; i < n; i++) if (!DukkanSeviyesi.SeviyeAtla(shop, true)) break;
                }, true, "kucuk-dg");
            y.SatirBitir();
        }

        void UiDukkanAyrinti(Yazici y, Shop s, RivalCompany rv)
        {
            var map = CityMap.I;
            var clock = GameClock.I;
            bool acikMi = ShopHours.IsOpen(s.def);
            // u283: çalışma saati ayrı satır değil: hap satırının ilk hapı (24 saat açıksa tek "24 saat açık")
            string saatHap = ShopHours.Of(s.def).Always ? Dil.L("24 saat açık") : ShopHours.StatusText(s.def);

            if (!map.IsUnlocked(s.tile))
            {
                y.Kucuk(Dil.F("Kilitli: önce \"{0}\" bölgesini aç.", CityMap.DistrictNames[s.def.unlockLevel]));
                // u128: sıradaki bölgeyse buradan açılır (eskiden yalnız Dükkanlar penceresinin başında)
                if (s.def.unlockLevel == map.UnlockLevel + 1)
                {
                    long bedel = CityMap.BolgeBedeli(s.def.unlockLevel);
                    string ad = CityMap.DistrictNames[s.def.unlockLevel];
                    y.Dugme(Dil.F("{0} bölgesini aç — {1}", ad, Ft(bedel)), () => AskConfirm(Dil.L("Yeni bölge aç"),
                        Dil.F("{0} {1} karşılığında açılsın mı? Serbest kasan: {2}. Bölge açmak geri alınamaz.", ad, Ft(bedel), Ft(EconomyManager.I.FreeCash)),
                        Dil.F("Evet, aç ({0})", Ft(bedel)), () => map.TryUnlockNext()), EconomyManager.I.FreeCash >= bedel, "vurgu");
                }
                return;
            }
            string agir = s.def.kgMax >= GameData.HeavyKg ? Dil.F("{0:0} kg üstü ağır siparişler gelir: arabalı kurye gerekir.", GameData.HeavyKg) : null;
            if (!s.contracted)
            {
                y.KutularBasla();
                y.Kutu(Dil.L("Komisyon"), $"%{s.Commission * 100f:0.#}", Dil.L("sepetten"));
                y.Kutu(Dil.L("Sepet"), $"{Ft(s.def.basketMin)}–{Ft(s.def.basketMax)}", $"{GameData.KgText(s.def.kgMin)}–{GameData.KgText(s.def.kgMax)}");
                y.Kutu(Dil.L("Hazırlık"), Dil.F("~{0:0} dk", s.def.prepMinutes), null);
                y.Kutu(Dil.L("Sözleşme"), Ft(s.def.contractCost), Dil.L("bir kez"));
                y.KutularBitir();
                y.HapSatirBasla();
                y.Hap(saatHap, acikMi ? null : "uyari", ShopHours.HoursText(s.def));
                if (agir != null) y.Hap(Dil.L("ağır: araba"), "uyari", agir);
                y.HapSatirBitir();
                var dukkan = s;
                if (DukkanSagligi.Kapali(s))
                    y.Uyari(Dil.F("Battı ve kapandı; {0} civarında yerine yeni bir işletme açılır.", clock.DateOf(s.resignBlockedUntil)));
                else if (clock.Day < s.resignBlockedUntil)
                    y.Uyari(Dil.F("Seninle çalışmayı bıraktı; {0} tarihinden sonra yeniden teklif edebilirsin.", clock.DateOf(s.resignBlockedUntil)));
                else
                    y.Dugme(Dil.F("Sözleşme imzala — {0}", Ft(s.def.contractCost)), () => ConfirmIfExpensive(dukkan.def.contractCost, Dil.L("Sözleşme imzala"),
                        Dil.F("{0} ile {1} karşılığında sözleşme imzalansın mı? ", dukkan.def.name, Ft(dukkan.def.contractCost)) +
                        Dil.F("Serbest kasan: {0}.", Ft(EconomyManager.I.FreeCash)),
                        () => map.SignContract(dukkan)), true, "vurgu");
                return;
            }
            if (rv == null) return;

            var shop = s;
            int fark = s.monthOrders - s.lastMonthOrders;
            int kalan = s.contractEndDay - clock.Day;
            float bonus = s.commissionBonus * 100f;
            y.KutularBasla();
            y.Kutu(Dil.L("Bu ay"), Dil.F("{0} sipariş", s.monthOrders), s.lastMonthOrders > 0 ? Dil.F("{0}{1} (geçen ay {2})", (fark >= 0 ? "+" : "−"), Mathf.Abs(fark), s.lastMonthOrders) : Dil.F("toplam {0}", s.ordersTotal),
                   null, null, s.lastMonthOrders > 0 ? (fark >= 0 ? U.Iyi : U.Kotu) : (Color?)null);
            y.Kutu(Dil.L("Komisyon"), $"%{s.Commission * 100f:0.#}", Mathf.Abs(bonus) > 0.01f ? Dil.F("temel %{0:0.#} ({1}{2:0.#})", s.def.commission * 100f, (bonus > 0 ? "+" : "−"), Mathf.Abs(bonus)) : Dil.L("temel oran"),
                   null, Dil.L("Pazarlıkla +2 puan, münhasırlıkla −3 puan değişir."), bonus > 0.01f ? U.Iyi : bonus < -0.01f ? U.Uyari : (Color?)null);
            // u283: "senin payın" kutusu yalnız rakip varken (yoksa %100 / "rakip yok" boşuna yer kaplıyordu); sözleşme bitişi kısa tarih
            if (s.rivalContracted && !s.exclusive)
                y.Kutu(Dil.L("Senin payın"), $"%{rv.MyFraction(s) * 100f:0}", rv.DukkanRakipleri(s), null,
                       Dil.L("Dükkanın müşterilerinin ne kadarı seni seçiyor: itibar, kurye sayısı ve hıza göre paylaşılır. Münhasırlık bütün rakipleri çıkarır."));
            y.Kutu(Dil.L("Sözleşme"), Dil.F("{0} gün", Mathf.Max(0, kalan)), clock.DateOf(s.contractEndDay).Split(',')[0], null, clock.DateOf(s.contractEndDay),
                   kalan <= 14 ? U.Uyari : (Color?)null);
            y.KutularBitir();

            if (DukkanSeviyesi.Uygun(s)) UiDukkanSeviyesi(y, s);

            // u281: iki çubuk (açıklamaları ? rozetinde), bir hap satırı, işlemler katlanır bölümde (kısa satır + kısa düğme)
            Color sc = Color.Lerp(new Color(0.9f, 0.3f, 0.3f), new Color(0.3f, 0.85f, 0.4f), s.satisfaction / 100f);
            y.Cubuk(Dil.L("Memnuniyet"), s.satisfaction / 100f, sc, $"{s.satisfaction:0}/100");
            y.Yardim(RivalCompany.PerformanceText(s));
            int sv = DukkanSadakati.Seviye(s);
            y.Cubuk(Dil.L("Sadakat"), s.sadakat / 100f, DukkanSadakatRengi(sv), $"{DukkanSadakati.Ad(s)} · {s.sadakat:0}/100");
            int kalanGun = DukkanSadakati.SonrakineGun(s);
            y.Yardim(Dil.F("Sadakat etkisi: {0}. ", DukkanSadakati.EtkiMetni(sv)) +
                     (sv >= 3 ? Dil.L("En üst seviye.") :
                      kalanGun > 0 ? Dil.F("{0} olmasına ~{1} gün (günde {2:+0.0;−0.0} puan; memnuniyet ve münhasırlık hızlandırır).", DukkanSadakati.Adlar[sv + 1], kalanGun, DukkanSadakati.GunlukArtis(s)) :
                      Dil.L("Şu an artmıyor: memnuniyeti yükselt ya da münhasırlık öner.")));

            y.HapSatirBasla();
            y.Hap(saatHap, acikMi ? null : "uyari", ShopHours.HoursText(s.def));
            if (s.exclusive) y.Hap(Dil.L("münhasır · +%15 sipariş"), "iyi");
            else if (!s.rivalContracted) y.Hap(Dil.L("rakip yok"));
            y.Hap(Dil.F("hazırlık ~{0:0} dk", Mutfak.TahminiDk(s)), s.oncelikli ? "iyi" : null, Mutfak.Ozet(s));
            y.Hap($"{Ft(s.def.basketMin)}–{Ft(s.def.basketMax)}", null, $"{GameData.KgText(s.def.kgMin)}–{GameData.KgText(s.def.kgMax)}");
            y.Hap(Dil.F("toplam {0} sipariş", s.ordersTotal));
            string soguk = SicakYemek.DukkanSatiri(s);
            if (soguk != null) y.Hap(Dil.F("%{0:0} soğuk", SicakYemek.DukkanOrani(s) * 100f), SicakYemek.DukkanOrani(s) >= SicakYemek.DukkanEsik ? "uyari" : null, soguk);
            if (agir != null) y.Hap(Dil.L("ağır: araba"), "uyari", agir);
            if (DukkanSeviyesi.Uygun(s) && !DukkanSeviyesi.Acik)
                y.Hap(Dil.L("ortaklık kilitli"), null,
                      Dil.F("Ortaklık seviyeleri \"{0}\" bölgesi açılınca başlar: dükkana yatırım yap, siparişleri katlansın.", CityMap.DistrictNames[DukkanSeviyesi.GerekenBolge]));
            if (s.oncelikli) y.Hap(Dil.L("öncelikli hazırlık"), "iyi",
                                   Dil.L("Öncelikli hazırlık anlaşması var: siparişlerin sıraya girmeden hazırlanıyor, dükkan komisyondan ") +
                                   Dil.F("{0:0} puan fazla alıyor.", Mutfak.OncelikKomisyon * 100f));
            y.HapSatirBitir();

            bool bekle = clock.Day < s.negotiateCooldownUntil;
            if (y.KatlanirBasla("dukkan-islem-" + s.Name, Dil.L("Anlaşma işlemleri"), bekle ? Dil.F("yeni teklif {0}", clock.DateOf(s.negotiateCooldownUntil)) : null))
            {
                y.AyarBaslik(Dil.L("Öncelikli hazırlık"),
                             s.oncelikli ? Dil.F("açık · komisyon −{0:0} puan", Mutfak.OncelikKomisyon * 100f)
                                         : Dil.F("yoğun saatte ~{0:0} → ~{1:0} dk · komisyon −{2:0} puan", Mutfak.YogunDk(s, false), Mutfak.YogunDk(s, true), Mutfak.OncelikKomisyon * 100f));
                y.SatirBasla();
                y.Dugme(s.oncelikli ? Dil.L("Bitir") : Dil.L("Anlaş"),
                    () => AskConfirm(shop.oncelikli ? Dil.L("Öncelikli hazırlığı bitir") : Dil.L("Öncelikli hazırlık anlaşması"),
                        shop.oncelikli
                            ? Dil.F("{0} ile öncelikli hazırlık anlaşması bitsin mi? Komisyonun {1:0} puan geri gelir ", shop.def.name, Mutfak.OncelikKomisyon * 100f) +
                              Dil.L("ama siparişlerin yoğun saatte yine mutfak sırasına girer. Dükkanın memnuniyeti biraz düşer.")
                            : Dil.F("{0} senin siparişlerini sıraya sokmadan hemen hazırlasın: temel hazırlık süresi %30 kısalır ve yoğun saatte ", shop.def.name) +
                              Dil.F("sıra uzamaz (yoğun saatte ~{0:0} dk yerine ~{1:0} dk). Karşılığında dükkan ", Mutfak.YogunDk(shop, false), Mutfak.YogunDk(shop, true)) +
                              Dil.F("komisyonundan {0:0} puan daha fazla pay alır (senin oranın %{1:0.#} → ", Mutfak.OncelikKomisyon * 100f, shop.Commission * 100f) +
                              Dil.F("%{0:0.#}). Dükkan memnun olur ve rakip teklif ederse daha zor gider. ", (shop.Commission - Mutfak.OncelikKomisyon) * 100f) +
                              Dil.F("Anlaşma en sık {0} günde bir değiştirilebilir.", Mutfak.DegisimBekleme),
                        shop.oncelikli ? Dil.L("Evet, bitir") : Dil.L("Evet, anlaş"), () => Mutfak.Degistir(shop, !shop.oncelikli)),
                    Mutfak.DegistirilebilirMi(s), "kucuk-dg");
                y.SatirBitir();

                y.AyarBaslik(Dil.L("Pazarlık"), Dil.F("komisyon +2 puan · şans %{0:0}", rv.NegotiateChance(s) * 100f));
                y.SatirBasla();
                y.Dugme(Dil.L("Pazarlık et"), () => rv.Negotiate(shop), rv.CanNegotiate(s), "kucuk-dg");
                y.SatirBitir();

                if (!s.exclusive)
                {
                    long prim = DukkanSadakati.Prim(s);
                    y.AyarBaslik(Dil.L("Münhasırlık"), Dil.L("rakipler çıkar, sipariş +%15, komisyon −3 puan"));
                    y.SatirBasla();
                    y.Dugme(Dil.F("Öner · şans %{0:0}", rv.ExclusiveChance(s) * 100f), () => AskConfirm(Dil.L("Münhasırlık öner"),
                            Dil.F("{0} sadece seninle çalışsın diye teklif edilsin mi? Kabul ederse bütün rakipler çıkar, siparişler %15 artar, ", shop.def.name) +
                            Dil.L("komisyonun 3 puan düşer ve sözleşme 6 ay uzar. Reddederse memnuniyeti biraz düşer ve 30 gün tekrar teklif edemezsin. ") +
                            Dil.F("Kabul ihtimali yaklaşık %{0:0}.", rv.ExclusiveChance(shop) * 100f),
                            Dil.L("Evet, teklif et"), () => rv.OfferExclusive(shop)), rv.CanOfferExclusive(s), "kucuk-dg");
                    y.Dugme(Dil.F("Primle {0} · şans %{1:0}", Ft(prim), rv.ExclusiveChance(s, true) * 100f), () => AskConfirm(Dil.L("Primli münhasırlık"),
                            Dil.F("{0} dükkanına münhasırlık karşılığında {1} imza primi teklif edilsin mi? Prim kabul ihtimalini ", shop.def.name, Ft(prim)) +
                            Dil.F("%{0:0}'den %{1:0}'e çıkarır ve sadece dükkan kabul ederse ödenir. ", rv.ExclusiveChance(shop) * 100f, rv.ExclusiveChance(shop, true) * 100f) +
                            Dil.L("Kabul ederse bütün rakipler çıkar, siparişler %15 artar, komisyonun 3 puan düşer ve sözleşme 6 ay uzar."),
                            Dil.L("Evet, primle teklif et"), () => rv.OfferExclusive(shop, true)), rv.CanOfferExclusivePrim(s), "kucuk-dg");
                    y.SatirBitir();
                }
            }
            y.KatlanirBitir();
        }

        static Color DukkanSadakatRengi(int seviye) =>
            seviye >= 3 ? new Color(0.95f, 0.75f, 0.3f) : seviye == 2 ? new Color(0.35f, 0.8f, 0.5f) : seviye == 1 ? new Color(0.45f, 0.7f, 1f) : new Color(0.6f, 0.62f, 0.68f);
    }
}
