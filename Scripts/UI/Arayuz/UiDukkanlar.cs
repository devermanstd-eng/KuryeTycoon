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

                y.Bolum(Dil.F("Açık bölge: {0}/{1} — {2}", map.UnlockLevel, map.MaxLevel, CityMap.DistrictNames[map.UnlockLevel]));
                if (map.UnlockLevel < map.MaxLevel)
                {
                    int sonraki = map.UnlockLevel + 1;
                    long bedel = CityMap.BolgeBedeli(sonraki);
                    y.Dugme(Dil.F("Yeni bölge aç: {0} — {1}", CityMap.DistrictNames[sonraki], Ft(bedel)), () => ui.AskConfirm(Dil.L("Yeni bölge aç"),
                        Dil.F("{0} {1} karşılığında açılsın mı? ", CityMap.DistrictNames[sonraki], Ft(bedel)) +
                        Dil.F("Serbest kasan: {0}. Bölge açmak geri alınamaz.", Ft(EconomyManager.I.FreeCash)),
                        Dil.F("Evet, aç ({0})", Ft(bedel)), () => map.TryUnlockNext()));
                }

                if (rv != null) Rakipler(rv);

                if (CrisisManager.I != null)
                {
                    y.KartBasla();
                    y.Baslik(Dil.L("Krizler ve kalıcı kararlar"));
                    y.Yardim(Dil.L("Ara sıra kriz çıkar: kurye grevi, uygulama çökmesi, akaryakıt zammı, yazın sıcak dalgası, platform çalışanları yasası. ") +
                             Dil.L("Her birinde bir seçim yaparsın; sonucu günlerce ya da haftalarca sürer."));
                    y.Kucuk(CrisisManager.I.StatusText);
                    y.KartBitir();
                }

                // Dükkanlar: filtreye göre (kendi marketin Market penceresinde)
                liste.Clear();
                foreach (var s in map.Shops)
                {
                    if (s.own) continue;
                    bool kilitli = !map.IsUnlocked(s.tile);
                    bool uy = filtreNo == 0 || (filtreNo == 1 && s.contracted) || (filtreNo == 2 && !s.contracted && !kilitli) || (filtreNo == 3 && kilitli);
                    if (uy) liste.Add(s);
                }
                // Restoranlardan reklam geliri (sponsorlu listeleme)
                var rk = RestoranReklam.I;
                if (rk != null)
                {
                    y.Bolum(Dil.L("Uygulamada öne çıkarma (restoran reklamları)"),
                            Dil.L("Sözleşmeli dükkanlar uygulamada öne çıkmak için satışlarının bir yüzdesini öder (Az %2,5 · Orta %4 · Yoğun %6); reklam alan dükkan daha çok sipariş alır. ") +
                            Dil.L("Ama uygulama reklamla dolunca müşteri memnuniyeti düşer: her teslimatın puanı biraz azalır. ") +
                            Dil.L("Reklamlar her gece yeniden dağıtılır, gelir o gece yazılır."));
                    y.SatirBasla();
                    for (int lv = 0; lv < RestoranReklam.SeviyeAdlari.Length; lv++)
                    {
                        int sec = lv;
                        y.Dugme(lv == rk.seviye ? $"● {RestoranReklam.SeviyeAdlari[lv]}" : RestoranReklam.SeviyeAdlari[lv],
                                () => rk.SeviyeAyarla(sec), lv != rk.seviye, "kucuk-dg");
                    }
                    y.SatirBitir();
                    if (rk.seviye > 0)
                    {
                        y.KV(Dil.L("Tahmini günlük gelir"), Dil.F("{0} · reklamlı dükkan talebi +%{1}", Ft(rk.TahminiGelir(rk.seviye)), 12 * rk.seviye));
                        y.KV(Dil.L("Müşteri memnuniyeti"), Dil.F("her teslimat −{0:0.00} yıldız", RestoranReklam.CezaOf(rk.seviye)), U.Uyari);
                        y.Kucuk(Dil.F("Dün {0} dükkan reklam aldı: {1}. Toplam reklam geliri {2}.", rk.dunSponsor, Ft(rk.dunGelir), Ft(rk.toplamGelir)));
                    }
                    else y.Kucuk(Dil.F("Kapalı. Az seviyede tahmini günlük gelir {0} (her teslimat −{1:0.00} yıldız).", Ft(rk.TahminiGelir(1)), RestoranReklam.CezaOf(1)));
                }

                y.Bolum(Dil.F("Dükkanlar ({0})", liste.Count));
                if (liste.Count == 0) y.Kucuk(Dil.L("Bu filtrede dükkan yok."));
                foreach (var s in liste)
                {
                    y.KartBasla();
                    bool ac = acik.Contains(s);
                    var dukkan = s;
                    DukkanBasligi(s, rv, ac, () => { if (!acik.Remove(dukkan)) acik.Add(dukkan); });
                    if (ac) ui.UiDukkanAyrinti(y, s, rv);
                    y.KartBitir();
                }
                y.Bitir();
            }

            void DukkanBasligi(Shop s, RivalCompany rv, bool ac, System.Action tik)
            {
                var map = CityMap.I;
                string durum;
                Color? renk;
                bool kilitli = !map.IsUnlocked(s.tile);
                if (kilitli) { durum = Dil.L("Kilitli"); renk = U.Soluk; }
                else if (s.exclusive) { durum = Dil.F("Münhasır · {0} · {1:0}/100", DukkanSadakati.Ad(s), s.satisfaction); renk = U.Iyi; }
                else if (s.contracted) { durum = Dil.F("Sözleşmeli · {0} · {1:0}/100", DukkanSadakati.Ad(s), s.satisfaction) + (DukkanSagligi.Zayif(s) ? $" · {DukkanSagligi.Durum(s)}" : ""); renk = s.satisfaction < 40f || DukkanSagligi.Zayif(s) ? U.Uyari : U.Iyi; }
                else if (DukkanSagligi.Kapali(s)) { durum = Dil.L("Kapandı"); renk = U.Kotu; }
                else if (GameClock.I.Day < s.resignBlockedUntil) { durum = Dil.L("Ayrıldı"); renk = U.Kotu; }
                else { durum = Dil.F("Sözleşme yok · {0}", Ft(s.def.contractCost)); renk = null; }
                y.AcilirBaslik(s.Name, durum, renk, ac, tik);
                if (kilitli)
                    y.Kucuk(Dil.F("{0} bölgesinde · komisyon %{1:0.#}", CityMap.DistrictNames[s.def.unlockLevel], s.def.commission * 100f));
                else if (!s.contracted)
                    y.Kucuk(Dil.F("Komisyon %{0:0.#} · sepet {1}–{2} · hazırlık ~{3:0} dk", s.Commission * 100f, Ft(s.def.basketMin), Ft(s.def.basketMax), s.def.prepMinutes));
                else
                {
                    int fark = s.monthOrders - s.lastMonthOrders;
                    string pay = s.exclusive ? Dil.L("münhasır") : s.rivalContracted && rv != null ? Dil.F("payın %{0:0}", rv.MyFraction(s) * 100f) : Dil.L("rakip yok");
                    y.Kucuk(Dil.F("Bu ay {0} sipariş", s.monthOrders) + (s.lastMonthOrders > 0 ? Dil.F(" ({0}{1} geçen aya göre)", (fark >= 0 ? "+" : "−"), Mathf.Abs(fark)) : "") +
                            Dil.F(" · komisyon %{0:0.#} · {1}", s.Commission * 100f, pay));
                }
            }

            void Rakipler(RivalCompany rv)
            {
                int sev = rv.TehditSeviyesi;
                y.KartBasla();
                y.Yazi(Dil.F("Rakipler · {0}", RivalCompany.SeviyeAdlari[sev]), "yz-baslik",
                       sev >= 2 ? U.Kotu : sev == 1 ? (Color?)new Color(1f, 0.62f, 0.2f) : null);
                y.Yardim(Dil.L("Bir dükkanla birden çok platform çalışabilir: siparişler itibar, kurye sayısı ve teslimat hızına göre paylaşılır. ") +
                         Dil.L("Münhasır dükkanlarda rakip yok. Sözleşmeler 6 ayda bir yenilenir; memnuniyet düşükse bir rakip araya girer. ") +
                         Dil.L("Moralsiz kuryelerini de ayartabilirler.\n\n") +
                         Dil.F("Rakiplerin sertliği pazar payına bağlı: %{0:0}'ten sonra tetikte (hamleler sıklaşır, yatırım ararlar), ", rv.TehditEsigi1 * 100f) +
                         Dil.F("%{0:0}'den sonra saldırıda (her hafta hamle, eğitimli kuryelerine %30 fazla teklif, münhasır dükkanlarına bile ", rv.TehditEsigi2 * 100f) +
                         Dil.L("teklif, fiyat savaşı en çok sipariş aldığın bölgede). Hamleler birkaç gün önceden sağ üstte görünür."));

                y.KutularBasla();
                float trend = rv.ShareTrend * 100f;
                y.Kutu(Dil.L("Pazar payın"), $"%{rv.MarketShare * 100f:0}", Dil.F("{0}{1:0.0} puan (hafta)", (trend >= 0f ? "+" : "−"), Mathf.Abs(trend)),
                       sev >= 2 ? U.Kotu : (Color?)null,
                       Dil.F("Eşikler: %{0:0} tetikte, %{1:0} saldırıda.", rv.TehditEsigi1 * 100f, rv.TehditEsigi2 * 100f),
                       trend > 0.05f ? U.Iyi : trend < -0.05f ? U.Kotu : (Color?)null);
                y.Kutu(Dil.L("Hizmetin"), $"×{rv.MyService:0.00}", Dil.F("{0:0} dk · %{1:0} geç", rv.myAvgMinutes, rv.myLateRate * 100f), null,
                       Dil.L("Müşteri gözündeki hızın: 40 dk ortalama nötr, her dakika hızlı ≈ +%2, geç kalanlar düşürür. ") +
                       Dil.L("Paylaşılan dükkanlarda müşteriler daha hızlı olana geçer."));
                y.Kutu(Dil.L("Toplam talep"), $"×{rv.ServiceDemandFactor:0.00}", Dil.L("hizmete göre"), null,
                       Dil.L("Hızlı ve dakik teslimat yaptıkça şehirde sipariş vermek isteyen insan sayısı artar."));
                y.KutularBitir();

                // Sen ve rakipler yan yana: farklar tek bakışta
                y.Tablo(new[] { Dil.L("Platform"), Dil.L("Pay"), Dil.L("İtibar"), Dil.L("Kurye"), Dil.L("Dükkan") }, true);
                int benimDukkan = 0;
                foreach (var d in CityMap.I.Shops) if (d.contracted && !d.own) benimDukkan++;
                y.Tablo(new[] { Dil.L("Sen"), $"%{rv.MarketShare * 100f:0}", $"{CompanyProfile.Reputation:0.0}",
                                CourierManager.I.Couriers.Count.ToString(), benimDukkan.ToString() }, false, UITheme.Accent);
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
                if (rv.shareHistory.Count > 1)
                {
                    var hs = new System.Text.StringBuilder(Dil.L("Payın son haftalar: "));
                    for (int i = 0; i < rv.shareHistory.Count; i++) hs.Append(i > 0 ? " → " : "").Append($"%{rv.shareHistory[i] * 100f:0}");
                    y.Bosluk(4);
                    y.Kucuk(hs.ToString());
                }
                if (rv.priceWarDays > 0 && rv.warDistrict > 0)
                    y.Uyari(Dil.F("Fiyat savaşı: {0} {1} bölgesinde ", (rv.RakipAt(rv.warOwner) != null ? rv.RakipAt(rv.warOwner).ad : "rakip"), CityMap.DistrictNames[rv.warDistrict]) +
                            Dil.F("{0} gün daha ücret kırıyor (oradaki siparişler −%{1:0}).", rv.priceWarDays, (1f - rv.warFactor) * 100f) +
                            (rv.savasGormezden ? Dil.L(" Karşılık vermedin: savaş bitince müşterilerin bir kısmı rakipte kalacak.") : ""));
                // Bölge sadakati: görmezden gelinen eski fiyat savaşlarının kalıcı izi
                for (int b = 1; b < rv.bolgeSadakat.Length; b++)
                {
                    float sad = rv.bolgeSadakat[b];
                    if (sad >= 0.995f) continue;
                    int bolge = b;
                    y.Cubuk(Dil.F("{0} sadakati", CityMap.DistrictNames[b]), sad, sad < 0.85f ? U.Kotu : U.Uyari, Dil.F("%{0:0} · siparişler −%{1:0}", sad * 100f, (1f - sad) * 100f));
                    y.Dugme(Dil.F("Geri kazanma kampanyası: kaybın yarısı geri — {0}", Ft(rv.GeriKazanmaBedeli)), () => ui.AskConfirm(Dil.L("Geri kazanma kampanyası"),
                            Dil.F("{0} bölgesinde indirim kuponu ve reklam kampanyası yapılsın mı? Rakibe alışan müşterilerin yarısı ", CityMap.DistrictNames[bolge]) +
                            Dil.F("hemen geri döner (sadakat %{0:0} → %{1:0}). ", rv.bolgeSadakat[bolge] * 100f, (rv.bolgeSadakat[bolge] + (1f - rv.bolgeSadakat[bolge]) * 0.5f) * 100f) +
                            Dil.F("Bedel {0}. {1} günde bir yapılabilir.", Ft(rv.GeriKazanmaBedeli), RivalCompany.GeriKazanmaBekleme),
                            Dil.L("Evet, kampanya yap"), () => rv.GeriKazan(bolge)), rv.GeriKazanabilirMi(b), "kucuk-dg");
                }
                y.KartBitir();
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
            if (!DukkanSeviyesi.Acik)
            {
                y.Kucuk(Dil.F("Ortaklık seviyeleri \"{0}\" bölgesi açılınca başlar: dükkana yatırım yap, siparişleri katlansın.", CityMap.DistrictNames[DukkanSeviyesi.GerekenBolge]));
                return;
            }
            var shop = s;
            int lv = s.seviye;
            int donum = DukkanSeviyesi.SonrakiDonum(lv);
            long bedel = DukkanSeviyesi.Bedel(s);
            long serbest = EconomyManager.I.FreeCash;
            float dolu = Mathf.Clamp01(lv / (float)donum);
            y.Cubuk(Dil.L("Ortaklık"), dolu, U.Iyi, Dil.F("{0}. seviye · sipariş ×{1:0.00}", lv, DukkanSeviyesi.Carpan(lv)));
            y.Kucuk(Dil.F("Sonraki dönüm noktası {0}. seviye ({1} seviye kaldı): siparişler ×{2:0.#}. ", donum, donum - lv, DukkanSeviyesi.DonumCarpani) +
                    Dil.F("Her seviye +%{0:0}.", DukkanSeviyesi.SeviyeBasiTalep * 100f));
            y.SatirBasla();
            y.Dugme(Dil.F("Seviye atla — {0}", Ft(bedel)), () => DukkanSeviyesi.SeviyeAtla(shop), serbest >= bedel, "kucuk-dg");
            int n = DukkanSeviyesi.AlinabilirSeviye(s, donum - lv, serbest, out long toplam);
            if (n > 1)
                y.Dugme(Dil.F("{0} seviye — {1}", n, Ft(toplam)), () =>
                {
                    for (int i = 0; i < n; i++) if (!DukkanSeviyesi.SeviyeAtla(shop, true)) break;
                }, true, "kucuk-dg");
            y.SatirBitir();
            var m = BolgeMudurleri.I != null ? BolgeMudurleri.I.MuduruOf(CityMap.RegionOf(s.tile)) : null;
            if (m != null && m.otoYatirim)
                y.Kucuk(Dil.F("Bölge müdürün {0} her sabah serbest kasanın %{1}'ine kadarını bu bölgenin dükkanlarına yatırıyor.", m.ad, m.yatirimYuzde));
        }

        void UiDukkanAyrinti(Yazici y, Shop s, RivalCompany rv)
        {
            var map = CityMap.I;
            var clock = GameClock.I;
            bool acikMi = ShopHours.IsOpen(s.def);
            y.Yazi($"{ShopHours.StatusText(s.def)} · {ShopHours.HoursText(s.def)}", acikMi ? "kucuk not-renk" : "kucuk uyari-renk");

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
                if (agir != null) y.Uyari(agir);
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
            y.Kutu(Dil.L("Senin payın"), s.exclusive || !s.rivalContracted ? "%100" : $"%{rv.MyFraction(s) * 100f:0}",
                   s.exclusive ? Dil.L("münhasır · +%15 sipariş") : s.rivalContracted ? rv.DukkanRakipleri(s) : Dil.L("rakip yok"), null,
                   s.rivalContracted && !s.exclusive ? Dil.L("Dükkanın müşterilerinin ne kadarı seni seçiyor: itibar, kurye sayısı ve hıza göre paylaşılır. Münhasırlık bütün rakipleri çıkarır.") : null);
            y.Kutu(Dil.L("Sözleşme"), Dil.F("{0} gün", Mathf.Max(0, kalan)), clock.DateOf(s.contractEndDay), null, null, kalan <= 14 ? U.Uyari : (Color?)null);
            y.KutularBitir();

            if (DukkanSeviyesi.Uygun(s)) UiDukkanSeviyesi(y, s);

            Color sc = Color.Lerp(new Color(0.9f, 0.3f, 0.3f), new Color(0.3f, 0.85f, 0.4f), s.satisfaction / 100f);
            y.Cubuk(Dil.L("Memnuniyet"), s.satisfaction / 100f, sc, $"{s.satisfaction:0}/100");
            int sv = DukkanSadakati.Seviye(s);
            y.Cubuk(Dil.L("Sadakat"), s.sadakat / 100f, DukkanSadakatRengi(sv), $"{DukkanSadakati.Ad(s)} · {s.sadakat:0}/100");
            int kalanGun = DukkanSadakati.SonrakineGun(s);
            y.Kucuk(Dil.F("Sadakat etkisi: {0}. ", DukkanSadakati.EtkiMetni(sv)) +
                    (sv >= 3 ? Dil.L("En üst seviye.") :
                     kalanGun > 0 ? Dil.F("{0} olmasına ~{1} gün (günde {2:+0.0;−0.0} puan; memnuniyet ve münhasırlık hızlandırır).", DukkanSadakati.Adlar[sv + 1], kalanGun, DukkanSadakati.GunlukArtis(s)) :
                     Dil.L("Şu an artmıyor: memnuniyeti yükselt ya da münhasırlık öner.")));
            y.Kucuk(RivalCompany.PerformanceText(s));
            string soguk = SicakYemek.DukkanSatiri(s);
            if (soguk != null) { if (SicakYemek.DukkanOrani(s) >= SicakYemek.DukkanEsik) y.Uyari(soguk); else y.Kucuk(soguk); }
            y.Kucuk(Dil.F("{0} · sepet {1}–{2} · ", Mutfak.Ozet(s), Ft(s.def.basketMin), Ft(s.def.basketMax)) +
                    Dil.F("{0}–{1} · toplam {2} sipariş", GameData.KgText(s.def.kgMin), GameData.KgText(s.def.kgMax), s.ordersTotal));
            if (agir != null) y.Uyari(agir);
            if (s.oncelikli)
                y.Yazi(Dil.L("Öncelikli hazırlık anlaşması var: siparişlerin sıraya girmeden hazırlanıyor, dükkan komisyondan ") +
                       Dil.F("{0:0} puan fazla alıyor.", Mutfak.OncelikKomisyon * 100f), "kucuk not-renk");
            y.Dugme(s.oncelikli
                    ? Dil.F("Öncelikli hazırlığı bitir (komisyon +{0:0} puan geri gelir)", Mutfak.OncelikKomisyon * 100f)
                    : Dil.F("Öncelikli hazırlık iste: yoğun saatte ~{0:0} dk → ~{1:0} dk · komisyon −{2:0} puan", Mutfak.YogunDk(s, false), Mutfak.YogunDk(s, true), Mutfak.OncelikKomisyon * 100f),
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
            y.SatirBasla();
            y.Dugme(Dil.F("Pazarlık: +2 puan (şans %{0:0})", rv.NegotiateChance(s) * 100f), () => rv.Negotiate(shop), rv.CanNegotiate(s), "kucuk-dg");
            y.Dugme(s.exclusive ? Dil.L("Münhasır") : Dil.F("Münhasırlık öner: −3 puan (şans %{0:0})", rv.ExclusiveChance(s) * 100f), () => AskConfirm(Dil.L("Münhasırlık öner"),
                    Dil.F("{0} sadece seninle çalışsın diye teklif edilsin mi? Kabul ederse bütün rakipler çıkar, siparişler %15 artar, ", shop.def.name) +
                    Dil.L("komisyonun 3 puan düşer ve sözleşme 6 ay uzar. Reddederse memnuniyeti biraz düşer ve 30 gün tekrar teklif edemezsin. ") +
                    Dil.F("Kabul ihtimali yaklaşık %{0:0}.", rv.ExclusiveChance(shop) * 100f),
                    Dil.L("Evet, teklif et"), () => rv.OfferExclusive(shop)), rv.CanOfferExclusive(s), "kucuk-dg");
            if (!s.exclusive)
            {
                long prim = DukkanSadakati.Prim(s);
                y.Dugme(Dil.F("Primli münhasırlık: {0} (şans %{1:0})", Ft(prim), rv.ExclusiveChance(s, true) * 100f), () => AskConfirm(Dil.L("Primli münhasırlık"),
                        Dil.F("{0} dükkanına münhasırlık karşılığında {1} imza primi teklif edilsin mi? Prim kabul ihtimalini ", shop.def.name, Ft(prim)) +
                        Dil.F("%{0:0}'den %{1:0}'e çıkarır ve sadece dükkan kabul ederse ödenir. ", rv.ExclusiveChance(shop) * 100f, rv.ExclusiveChance(shop, true) * 100f) +
                        Dil.L("Kabul ederse bütün rakipler çıkar, siparişler %15 artar, komisyonun 3 puan düşer ve sözleşme 6 ay uzar."),
                        Dil.L("Evet, primle teklif et"), () => rv.OfferExclusive(shop, true)), rv.CanOfferExclusivePrim(s), "kucuk-dg");
            }
            y.SatirBitir();
            if (clock.Day < s.negotiateCooldownUntil)
                y.Kucuk(Dil.F("Yeni teklif için {0} tarihini bekle.", clock.DateOf(s.negotiateCooldownUntil)));
        }

        static Color DukkanSadakatRengi(int seviye) =>
            seviye >= 3 ? new Color(0.95f, 0.75f, 0.3f) : seviye == 2 ? new Color(0.35f, 0.8f, 0.5f) : seviye == 1 ? new Color(0.45f, 0.7f, 1f) : new Color(0.6f, 0.62f, 0.68f);
    }
}
