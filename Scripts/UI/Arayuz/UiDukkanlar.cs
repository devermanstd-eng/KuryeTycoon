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
                filtre = U.SecenekEkle(ust, new[] { "Hepsi", "Sözleşmeli", "Sözleşme yok", "Kilitli" }, () => filtreNo, v => filtreNo = v);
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

                y.Bolum($"Açık bölge: {map.UnlockLevel}/{map.MaxLevel} — {CityMap.DistrictNames[map.UnlockLevel]}");
                if (map.UnlockLevel < map.MaxLevel)
                {
                    int sonraki = map.UnlockLevel + 1;
                    long bedel = CityMap.BolgeBedeli(sonraki);
                    y.Dugme($"Yeni bölge aç: {CityMap.DistrictNames[sonraki]} — {Ft(bedel)}", () => ui.AskConfirm("Yeni bölge aç",
                        $"{CityMap.DistrictNames[sonraki]} {Ft(bedel)} karşılığında açılsın mı? " +
                        $"Serbest kasan: {Ft(EconomyManager.I.FreeCash)}. Bölge açmak geri alınamaz.",
                        $"Evet, aç ({Ft(bedel)})", () => map.TryUnlockNext()));
                }

                if (rv != null) Rakipler(rv);

                if (CrisisManager.I != null)
                {
                    y.KartBasla();
                    y.Baslik("Krizler ve kalıcı kararlar");
                    y.Yardim("Ara sıra kriz çıkar: kurye grevi, uygulama çökmesi, akaryakıt zammı, yazın sıcak dalgası, platform çalışanları yasası. " +
                             "Her birinde bir seçim yaparsın; sonucu günlerce ya da haftalarca sürer.");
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
                    y.Bolum("Uygulamada öne çıkarma (restoran reklamları)",
                            "Sözleşmeli dükkanlar uygulamada öne çıkmak için satışlarının bir yüzdesini öder (Az %2,5 · Orta %4 · Yoğun %6); reklam alan dükkan daha çok sipariş alır. " +
                            "Ama uygulama reklamla dolunca müşteri memnuniyeti düşer: her teslimatın puanı biraz azalır. " +
                            "Reklamlar her gece yeniden dağıtılır, gelir o gece yazılır.");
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
                        y.KV("Tahmini günlük gelir", $"{Ft(rk.TahminiGelir(rk.seviye))} · reklamlı dükkan talebi +%{12 * rk.seviye}");
                        y.KV("Müşteri memnuniyeti", $"her teslimat −{RestoranReklam.CezaOf(rk.seviye):0.00} yıldız", U.Uyari);
                        y.Kucuk($"Dün {rk.dunSponsor} dükkan reklam aldı: {Ft(rk.dunGelir)}. Toplam reklam geliri {Ft(rk.toplamGelir)}.");
                    }
                    else y.Kucuk($"Kapalı. Az seviyede tahmini günlük gelir {Ft(rk.TahminiGelir(1))} (her teslimat −{RestoranReklam.CezaOf(1):0.00} yıldız).");
                }

                y.Bolum($"Dükkanlar ({liste.Count})");
                if (liste.Count == 0) y.Kucuk("Bu filtrede dükkan yok.");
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
                if (kilitli) { durum = "Kilitli"; renk = U.Soluk; }
                else if (s.exclusive) { durum = $"Münhasır · {DukkanSadakati.Ad(s)} · {s.satisfaction:0}/100"; renk = U.Iyi; }
                else if (s.contracted) { durum = $"Sözleşmeli · {DukkanSadakati.Ad(s)} · {s.satisfaction:0}/100" + (DukkanSagligi.Zayif(s) ? $" · {DukkanSagligi.Durum(s)}" : ""); renk = s.satisfaction < 40f || DukkanSagligi.Zayif(s) ? U.Uyari : U.Iyi; }
                else if (DukkanSagligi.Kapali(s)) { durum = "Kapandı"; renk = U.Kotu; }
                else if (GameClock.I.Day < s.resignBlockedUntil) { durum = "Ayrıldı"; renk = U.Kotu; }
                else { durum = $"Sözleşme yok · {Ft(s.def.contractCost)}"; renk = null; }
                y.AcilirBaslik(s.Name, durum, renk, ac, tik);
                if (kilitli)
                    y.Kucuk($"{CityMap.DistrictNames[s.def.unlockLevel]} bölgesinde · komisyon %{s.def.commission * 100f:0.#}");
                else if (!s.contracted)
                    y.Kucuk($"Komisyon %{s.Commission * 100f:0.#} · sepet {Ft(s.def.basketMin)}–{Ft(s.def.basketMax)} · hazırlık ~{s.def.prepMinutes:0} dk");
                else
                {
                    int fark = s.monthOrders - s.lastMonthOrders;
                    string pay = s.exclusive ? "münhasır" : s.rivalContracted && rv != null ? $"payın %{rv.MyFraction(s) * 100f:0}" : "rakip yok";
                    y.Kucuk($"Bu ay {s.monthOrders} sipariş" + (s.lastMonthOrders > 0 ? $" ({(fark >= 0 ? "+" : "−")}{Mathf.Abs(fark)} geçen aya göre)" : "") +
                            $" · komisyon %{s.Commission * 100f:0.#} · {pay}");
                }
            }

            void Rakipler(RivalCompany rv)
            {
                int sev = rv.TehditSeviyesi;
                y.KartBasla();
                y.Yazi($"Rakipler · {RivalCompany.SeviyeAdlari[sev]}", "yz-baslik",
                       sev >= 2 ? U.Kotu : sev == 1 ? (Color?)new Color(1f, 0.62f, 0.2f) : null);
                y.Yardim("Bir dükkanla birden çok platform çalışabilir: siparişler itibar, kurye sayısı ve teslimat hızına göre paylaşılır. " +
                         "Münhasır dükkanlarda rakip yok. Sözleşmeler 6 ayda bir yenilenir; memnuniyet düşükse bir rakip araya girer. " +
                         "Moralsiz kuryelerini de ayartabilirler.\n\n" +
                         $"Rakiplerin sertliği pazar payına bağlı: %{rv.TehditEsigi1 * 100f:0}'ten sonra tetikte (hamleler sıklaşır, yatırım ararlar), " +
                         $"%{rv.TehditEsigi2 * 100f:0}'den sonra saldırıda (her hafta hamle, eğitimli kuryelerine %30 fazla teklif, münhasır dükkanlarına bile " +
                         "teklif, fiyat savaşı en çok sipariş aldığın bölgede). Hamleler birkaç gün önceden sağ üstte görünür.");

                y.KutularBasla();
                float trend = rv.ShareTrend * 100f;
                y.Kutu("Pazar payın", $"%{rv.MarketShare * 100f:0}", $"{(trend >= 0f ? "+" : "−")}{Mathf.Abs(trend):0.0} puan (hafta)",
                       sev >= 2 ? U.Kotu : (Color?)null,
                       $"Eşikler: %{rv.TehditEsigi1 * 100f:0} tetikte, %{rv.TehditEsigi2 * 100f:0} saldırıda.",
                       trend > 0.05f ? U.Iyi : trend < -0.05f ? U.Kotu : (Color?)null);
                y.Kutu("Hizmetin", $"×{rv.MyService:0.00}", $"{rv.myAvgMinutes:0} dk · %{rv.myLateRate * 100f:0} geç", null,
                       "Müşteri gözündeki hızın: 40 dk ortalama nötr, her dakika hızlı ≈ +%2, geç kalanlar düşürür. " +
                       "Paylaşılan dükkanlarda müşteriler daha hızlı olana geçer.");
                y.Kutu("Toplam talep", $"×{rv.ServiceDemandFactor:0.00}", "hizmete göre", null,
                       "Hızlı ve dakik teslimat yaptıkça şehirde sipariş vermek isteyen insan sayısı artar.");
                y.KutularBitir();

                // Sen ve rakipler yan yana: farklar tek bakışta
                y.Tablo(new[] { "Platform", "Pay", "İtibar", "Kurye", "Dükkan" }, true);
                int benimDukkan = 0;
                foreach (var d in CityMap.I.Shops) if (d.contracted && !d.own) benimDukkan++;
                y.Tablo(new[] { "Sen", $"%{rv.MarketShare * 100f:0}", $"{CompanyProfile.Reputation:0.0}",
                                CourierManager.I.Couriers.Count.ToString(), benimDukkan.ToString() }, false, UITheme.Accent);
                for (int ri = 0; ri < rv.Rakipler.Count; ri++)
                {
                    var r = rv.Rakipler[ri];
                    string itibar = r.marketingDays > 0 ? $"{r.EffectiveReputation:0.0}*" : $"{r.reputation:0.0}";
                    y.Tablo(new[] { r.ad, $"%{rv.PayiOf(r) * 100f:0}", itibar, r.couriers.ToString(), rv.ShopCountOf(ri).ToString() }, false, r.renk,
                            new Color?[] { null, null, r.marketingDays > 0 ? U.Uyari : (Color?)null, null, null },
                            $"{r.ad} · {r.Tanim} · tavrı: {r.MoodText}{(r.fundingRounds > 0 ? $" · yatırım turu {r.fundingRounds}" : "")}\n" +
                            $"~{r.deliveriesLastWeek} teslimat/hafta · ~{r.avgMinutes:0} dk, %{r.lateRate * 100f:0} geç (×{r.Service:0.00})" +
                            (r.marketingDays > 0 ? $"\nReklam atağı: {r.marketingDays} gün daha müşterilere daha iyi görünüyor (*)." : ""));
                }
                if (rv.shareHistory.Count > 1)
                {
                    var hs = new System.Text.StringBuilder("Payın son haftalar: ");
                    for (int i = 0; i < rv.shareHistory.Count; i++) hs.Append(i > 0 ? " → " : "").Append($"%{rv.shareHistory[i] * 100f:0}");
                    y.Bosluk(4);
                    y.Kucuk(hs.ToString());
                }
                if (rv.priceWarDays > 0 && rv.warDistrict > 0)
                    y.Uyari($"Fiyat savaşı: {(rv.RakipAt(rv.warOwner) != null ? rv.RakipAt(rv.warOwner).ad : "rakip")} {CityMap.DistrictNames[rv.warDistrict]} bölgesinde " +
                            $"{rv.priceWarDays} gün daha ücret kırıyor (oradaki siparişler −%{(1f - rv.warFactor) * 100f:0})." +
                            (rv.savasGormezden ? " Karşılık vermedin: savaş bitince müşterilerin bir kısmı rakipte kalacak." : ""));
                // Bölge sadakati: görmezden gelinen eski fiyat savaşlarının kalıcı izi
                for (int b = 1; b < rv.bolgeSadakat.Length; b++)
                {
                    float sad = rv.bolgeSadakat[b];
                    if (sad >= 0.995f) continue;
                    int bolge = b;
                    y.Cubuk($"{CityMap.DistrictNames[b]} sadakati", sad, sad < 0.85f ? U.Kotu : U.Uyari, $"%{sad * 100f:0} · siparişler −%{(1f - sad) * 100f:0}");
                    y.Dugme($"Geri kazanma kampanyası: kaybın yarısı geri — {Ft(rv.GeriKazanmaBedeli)}", () => ui.AskConfirm("Geri kazanma kampanyası",
                            $"{CityMap.DistrictNames[bolge]} bölgesinde indirim kuponu ve reklam kampanyası yapılsın mı? Rakibe alışan müşterilerin yarısı " +
                            $"hemen geri döner (sadakat %{rv.bolgeSadakat[bolge] * 100f:0} → %{(rv.bolgeSadakat[bolge] + (1f - rv.bolgeSadakat[bolge]) * 0.5f) * 100f:0}). " +
                            $"Bedel {Ft(rv.GeriKazanmaBedeli)}. {RivalCompany.GeriKazanmaBekleme} günde bir yapılabilir.",
                            "Evet, kampanya yap", () => rv.GeriKazan(bolge)), rv.GeriKazanabilirMi(b), "kucuk-dg");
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
                y.Kucuk($"Ortaklık seviyeleri \"{CityMap.DistrictNames[DukkanSeviyesi.GerekenBolge]}\" bölgesi açılınca başlar: dükkana yatırım yap, siparişleri katlansın.");
                return;
            }
            var shop = s;
            int lv = s.seviye;
            int donum = DukkanSeviyesi.SonrakiDonum(lv);
            long bedel = DukkanSeviyesi.Bedel(s);
            long serbest = EconomyManager.I.FreeCash;
            float dolu = Mathf.Clamp01(lv / (float)donum);
            y.Cubuk("Ortaklık", dolu, U.Iyi, $"{lv}. seviye · sipariş ×{DukkanSeviyesi.Carpan(lv):0.00}");
            y.Kucuk($"Sonraki dönüm noktası {donum}. seviye ({donum - lv} seviye kaldı): siparişler ×{DukkanSeviyesi.DonumCarpani:0.#}. " +
                    $"Her seviye +%{DukkanSeviyesi.SeviyeBasiTalep * 100f:0}.");
            y.SatirBasla();
            y.Dugme($"Seviye atla — {Ft(bedel)}", () => DukkanSeviyesi.SeviyeAtla(shop), serbest >= bedel, "kucuk-dg");
            int n = DukkanSeviyesi.AlinabilirSeviye(s, donum - lv, serbest, out long toplam);
            if (n > 1)
                y.Dugme($"{n} seviye — {Ft(toplam)}", () =>
                {
                    for (int i = 0; i < n; i++) if (!DukkanSeviyesi.SeviyeAtla(shop, true)) break;
                }, true, "kucuk-dg");
            y.SatirBitir();
            var m = BolgeMudurleri.I != null ? BolgeMudurleri.I.MuduruOf(CityMap.RegionOf(s.tile)) : null;
            if (m != null && m.otoYatirim)
                y.Kucuk($"Bölge müdürün {m.ad} her sabah serbest kasanın %{m.yatirimYuzde}'ine kadarını bu bölgenin dükkanlarına yatırıyor.");
        }

        void UiDukkanAyrinti(Yazici y, Shop s, RivalCompany rv)
        {
            var map = CityMap.I;
            var clock = GameClock.I;
            bool acikMi = ShopHours.IsOpen(s.def);
            y.Yazi($"{ShopHours.StatusText(s.def)} · {ShopHours.HoursText(s.def)}", acikMi ? "kucuk not-renk" : "kucuk uyari-renk");

            if (!map.IsUnlocked(s.tile))
            {
                y.Kucuk($"Kilitli: önce \"{CityMap.DistrictNames[s.def.unlockLevel]}\" bölgesini aç.");
                // u128: sıradaki bölgeyse buradan açılır (eskiden yalnız Dükkanlar penceresinin başında)
                if (s.def.unlockLevel == map.UnlockLevel + 1)
                {
                    long bedel = CityMap.BolgeBedeli(s.def.unlockLevel);
                    string ad = CityMap.DistrictNames[s.def.unlockLevel];
                    y.Dugme($"{ad} bölgesini aç — {Ft(bedel)}", () => AskConfirm("Yeni bölge aç",
                        $"{ad} {Ft(bedel)} karşılığında açılsın mı? Serbest kasan: {Ft(EconomyManager.I.FreeCash)}. Bölge açmak geri alınamaz.",
                        $"Evet, aç ({Ft(bedel)})", () => map.TryUnlockNext()), EconomyManager.I.FreeCash >= bedel, "vurgu");
                }
                return;
            }
            string agir = s.def.kgMax >= GameData.HeavyKg ? $"{GameData.HeavyKg:0} kg üstü ağır siparişler gelir: arabalı kurye gerekir." : null;
            if (!s.contracted)
            {
                y.KutularBasla();
                y.Kutu("Komisyon", $"%{s.Commission * 100f:0.#}", "sepetten");
                y.Kutu("Sepet", $"{Ft(s.def.basketMin)}–{Ft(s.def.basketMax)}", $"{GameData.KgText(s.def.kgMin)}–{GameData.KgText(s.def.kgMax)}");
                y.Kutu("Hazırlık", $"~{s.def.prepMinutes:0} dk", null);
                y.Kutu("Sözleşme", Ft(s.def.contractCost), "bir kez");
                y.KutularBitir();
                if (agir != null) y.Uyari(agir);
                var dukkan = s;
                if (DukkanSagligi.Kapali(s))
                    y.Uyari($"Battı ve kapandı; {clock.DateOf(s.resignBlockedUntil)} civarında yerine yeni bir işletme açılır.");
                else if (clock.Day < s.resignBlockedUntil)
                    y.Uyari($"Seninle çalışmayı bıraktı; {clock.DateOf(s.resignBlockedUntil)} tarihinden sonra yeniden teklif edebilirsin.");
                else
                    y.Dugme($"Sözleşme imzala — {Ft(s.def.contractCost)}", () => ConfirmIfExpensive(dukkan.def.contractCost, "Sözleşme imzala",
                        $"{dukkan.def.name} ile {Ft(dukkan.def.contractCost)} karşılığında sözleşme imzalansın mı? " +
                        $"Serbest kasan: {Ft(EconomyManager.I.FreeCash)}.",
                        () => map.SignContract(dukkan)), true, "vurgu");
                return;
            }
            if (rv == null) return;

            var shop = s;
            int fark = s.monthOrders - s.lastMonthOrders;
            int kalan = s.contractEndDay - clock.Day;
            float bonus = s.commissionBonus * 100f;
            y.KutularBasla();
            y.Kutu("Bu ay", $"{s.monthOrders} sipariş", s.lastMonthOrders > 0 ? $"{(fark >= 0 ? "+" : "−")}{Mathf.Abs(fark)} (geçen ay {s.lastMonthOrders})" : $"toplam {s.ordersTotal}",
                   null, null, s.lastMonthOrders > 0 ? (fark >= 0 ? U.Iyi : U.Kotu) : (Color?)null);
            y.Kutu("Komisyon", $"%{s.Commission * 100f:0.#}", Mathf.Abs(bonus) > 0.01f ? $"temel %{s.def.commission * 100f:0.#} ({(bonus > 0 ? "+" : "−")}{Mathf.Abs(bonus):0.#})" : "temel oran",
                   null, "Pazarlıkla +2 puan, münhasırlıkla −3 puan değişir.", bonus > 0.01f ? U.Iyi : bonus < -0.01f ? U.Uyari : (Color?)null);
            y.Kutu("Senin payın", s.exclusive || !s.rivalContracted ? "%100" : $"%{rv.MyFraction(s) * 100f:0}",
                   s.exclusive ? "münhasır · +%15 sipariş" : s.rivalContracted ? rv.DukkanRakipleri(s) : "rakip yok", null,
                   s.rivalContracted && !s.exclusive ? "Dükkanın müşterilerinin ne kadarı seni seçiyor: itibar, kurye sayısı ve hıza göre paylaşılır. Münhasırlık bütün rakipleri çıkarır." : null);
            y.Kutu("Sözleşme", $"{Mathf.Max(0, kalan)} gün", clock.DateOf(s.contractEndDay), null, null, kalan <= 14 ? U.Uyari : (Color?)null);
            y.KutularBitir();

            if (DukkanSeviyesi.Uygun(s)) UiDukkanSeviyesi(y, s);

            Color sc = Color.Lerp(new Color(0.9f, 0.3f, 0.3f), new Color(0.3f, 0.85f, 0.4f), s.satisfaction / 100f);
            y.Cubuk("Memnuniyet", s.satisfaction / 100f, sc, $"{s.satisfaction:0}/100");
            int sv = DukkanSadakati.Seviye(s);
            y.Cubuk("Sadakat", s.sadakat / 100f, DukkanSadakatRengi(sv), $"{DukkanSadakati.Ad(s)} · {s.sadakat:0}/100");
            int kalanGun = DukkanSadakati.SonrakineGun(s);
            y.Kucuk($"Sadakat etkisi: {DukkanSadakati.EtkiMetni(sv)}. " +
                    (sv >= 3 ? "En üst seviye." :
                     kalanGun > 0 ? $"{DukkanSadakati.Adlar[sv + 1]} olmasına ~{kalanGun} gün (günde {DukkanSadakati.GunlukArtis(s):+0.0;−0.0} puan; memnuniyet ve münhasırlık hızlandırır)." :
                     "Şu an artmıyor: memnuniyeti yükselt ya da münhasırlık öner."));
            y.Kucuk(RivalCompany.PerformanceText(s));
            y.Kucuk($"{Mutfak.Ozet(s)} · sepet {Ft(s.def.basketMin)}–{Ft(s.def.basketMax)} · " +
                    $"{GameData.KgText(s.def.kgMin)}–{GameData.KgText(s.def.kgMax)} · toplam {s.ordersTotal} sipariş");
            if (agir != null) y.Uyari(agir);
            if (s.oncelikli)
                y.Yazi($"Öncelikli hazırlık anlaşması var: siparişlerin sıraya girmeden hazırlanıyor, dükkan komisyondan " +
                       $"{Mutfak.OncelikKomisyon * 100f:0} puan fazla alıyor.", "kucuk not-renk");
            y.Dugme(s.oncelikli
                    ? $"Öncelikli hazırlığı bitir (komisyon +{Mutfak.OncelikKomisyon * 100f:0} puan geri gelir)"
                    : $"Öncelikli hazırlık iste: yoğun saatte ~{Mutfak.YogunDk(s, false):0} dk → ~{Mutfak.YogunDk(s, true):0} dk · komisyon −{Mutfak.OncelikKomisyon * 100f:0} puan",
                () => AskConfirm(shop.oncelikli ? "Öncelikli hazırlığı bitir" : "Öncelikli hazırlık anlaşması",
                    shop.oncelikli
                        ? $"{shop.def.name} ile öncelikli hazırlık anlaşması bitsin mi? Komisyonun {Mutfak.OncelikKomisyon * 100f:0} puan geri gelir " +
                          "ama siparişlerin yoğun saatte yine mutfak sırasına girer. Dükkanın memnuniyeti biraz düşer."
                        : $"{shop.def.name} senin siparişlerini sıraya sokmadan hemen hazırlasın: temel hazırlık süresi %30 kısalır ve yoğun saatte " +
                          $"sıra uzamaz (yoğun saatte ~{Mutfak.YogunDk(shop, false):0} dk yerine ~{Mutfak.YogunDk(shop, true):0} dk). Karşılığında dükkan " +
                          $"komisyonundan {Mutfak.OncelikKomisyon * 100f:0} puan daha fazla pay alır (senin oranın %{shop.Commission * 100f:0.#} → " +
                          $"%{(shop.Commission - Mutfak.OncelikKomisyon) * 100f:0.#}). Dükkan memnun olur ve rakip teklif ederse daha zor gider. " +
                          $"Anlaşma en sık {Mutfak.DegisimBekleme} günde bir değiştirilebilir.",
                    shop.oncelikli ? "Evet, bitir" : "Evet, anlaş", () => Mutfak.Degistir(shop, !shop.oncelikli)),
                Mutfak.DegistirilebilirMi(s), "kucuk-dg");
            y.SatirBasla();
            y.Dugme($"Pazarlık: +2 puan (şans %{rv.NegotiateChance(s) * 100f:0})", () => rv.Negotiate(shop), rv.CanNegotiate(s), "kucuk-dg");
            y.Dugme(s.exclusive ? "Münhasır" : $"Münhasırlık öner: −3 puan (şans %{rv.ExclusiveChance(s) * 100f:0})", () => AskConfirm("Münhasırlık öner",
                    $"{shop.def.name} sadece seninle çalışsın diye teklif edilsin mi? Kabul ederse bütün rakipler çıkar, siparişler %15 artar, " +
                    "komisyonun 3 puan düşer ve sözleşme 6 ay uzar. Reddederse memnuniyeti biraz düşer ve 30 gün tekrar teklif edemezsin. " +
                    $"Kabul ihtimali yaklaşık %{rv.ExclusiveChance(shop) * 100f:0}.",
                    "Evet, teklif et", () => rv.OfferExclusive(shop)), rv.CanOfferExclusive(s), "kucuk-dg");
            if (!s.exclusive)
            {
                long prim = DukkanSadakati.Prim(s);
                y.Dugme($"Primli münhasırlık: {Ft(prim)} (şans %{rv.ExclusiveChance(s, true) * 100f:0})", () => AskConfirm("Primli münhasırlık",
                        $"{shop.def.name} dükkanına münhasırlık karşılığında {Ft(prim)} imza primi teklif edilsin mi? Prim kabul ihtimalini " +
                        $"%{rv.ExclusiveChance(shop) * 100f:0}'den %{rv.ExclusiveChance(shop, true) * 100f:0}'e çıkarır ve sadece dükkan kabul ederse ödenir. " +
                        "Kabul ederse bütün rakipler çıkar, siparişler %15 artar, komisyonun 3 puan düşer ve sözleşme 6 ay uzar.",
                        "Evet, primle teklif et", () => rv.OfferExclusive(shop, true)), rv.CanOfferExclusivePrim(s), "kucuk-dg");
            }
            y.SatirBitir();
            if (clock.Day < s.negotiateCooldownUntil)
                y.Kucuk($"Yeni teklif için {clock.DateOf(s.negotiateCooldownUntil)} tarihini bekle.");
        }

        static Color DukkanSadakatRengi(int seviye) =>
            seviye >= 3 ? new Color(0.95f, 0.75f, 0.3f) : seviye == 2 ? new Color(0.35f, 0.8f, 0.5f) : seviye == 1 ? new Color(0.45f, 0.7f, 1f) : new Color(0.6f, 0.62f, 0.68f);
    }
}
