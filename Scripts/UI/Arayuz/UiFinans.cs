using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>
    /// Finans penceresi (UI Toolkit, Yazıcı ile). Üstte (kaymaz) sayfalar: Özet · Ödemeler · Vergi · Hareketler · Diğer.
    /// Sade: Özet sayı kutularıyla başlar (harcanabilir, bugün ve dün net, sabit gider), gelir-gider "bugün | dün" tablosunda
    /// yan yana; kredide sadece sıradaki taksit ve ilerleme görünür, taksit planı açılır. Açıklamalar "?" ipuçlarında.
    /// </summary>
    public partial class GameUI
    {
        class UiFinans : UiSekme
        {
            Yazici y;
            U.Secenekler sayfalar;
            int gosterilenSayfa = -1;
            bool taksitPlani;

            protected override void Kur()
            {
                sayfalar = U.SecenekEkle(Ust(), new[] { Dil.L("Özet"), Dil.L("Ödemeler"), Dil.L("Vergi"), Dil.L("Hareketler"), Dil.L("Diğer") },
                                         () => ui.financePage, v => { ui.financePage = v; Yenile(); });
                sayfalar.kok.style.marginTop = 2;
                sayfalar.kok.style.marginBottom = 8;
                y = new Yazici(ui, kok);
            }

            public override void Yenile()
            {
                var e = EconomyManager.I;
                var clock = GameClock.I;
                if (e == null || clock == null) return;
                sayfalar.Yenile();
                if (gosterilenSayfa != ui.financePage)
                {
                    gosterilenSayfa = ui.financePage;
                    // Sayfa değişince kaydırma başa dönsün
                    var sv = kok.GetFirstAncestorOfType<UnityEngine.UIElements.ScrollView>();
                    if (sv != null) sv.scrollOffset = Vector2.zero;
                }
                y.Basla();
                switch (ui.financePage)
                {
                    case 0: Ozet(e); break;
                    case 1: Odemeler(e); break;
                    case 2: Vergi(e, clock); break;
                    case 3: Hareketler(e); break;
                    default:
                        Sigorta(e);
                        KilometreTaslari();
                        ui.FaturaDigerleri(y);   // u283: büyük hedefler, kartlar, tefeci, çift ya da hiç, iflas (Özet'ten taşındı)
                        break;
                }
                y.Bitir();
            }

            /// <summary>
            /// u283: Özet üç soruya sırayla cevap verir: "ne kadar param var" (kutular), "kasadan ne zaman ne çıkacak" (yaklaşan
            /// ödemeler tablosu + sıradaki faturanın düğmeleri), "bugün dünden iyi mi" (bugün | dün tablosu). Fatura listesi, kredi,
            /// yatırım ve işletme giderleri en altta kapalı bölümlerde; büyük hedefler, tefeci, çift ya da hiç ve iflas Diğer'de.
            /// </summary>
            void Ozet(EconomyManager e)
            {
                var dun = e.Yesterday;
                long bugunNet = e.Today.Profit - e.Today.penalties;
                y.KutularBasla();
                y.Kutu(Dil.L("Harcanabilir"), Ft(e.FreeCash), Dil.F("kasa {0}", Ft(e.money)), e.FreeCash < 0 ? U.Kotu : (Color?)null,
                       Dil.L("Serbest kasa = ana kasa − kuryelerin hesaplarında bekleyen ve yatacak paralar + kuryelerdeki nakit (şirkete borçları). ") +
                       Dil.L("Geliştirme, ekipman, sözleşme gibi harcamalar serbest kasadan yapılır."));
                y.Kutu(Dil.L("Bugün net"), Ft(bugunNet), Dil.F("{0} teslimat", e.Today.deliveries), MoneyColor(bugunNet));
                if (dun != null)
                {
                    long dunNet = dun.Profit - dun.penalties;
                    y.Kutu(Dil.L("Dün net"), Ft(dunNet), dun.deliveries > 0 ? Dil.F("paket başı {0}", Ft(dun.DeliveryProfit / dun.deliveries)) : "", MoneyColor(dunNet));
                }
                y.KutularBitir();
                if (e.bankLoanRemaining > 0)
                    y.Uyari(Dil.F("Acil banka kredisi: kalan {0} · her gün {1} kesilir", Ft(e.bankLoanRemaining), Ft(e.bankLoanDaily)));
                if (e.taxDebt > 0)
                {
                    y.Uyari(Dil.F("Vergi borcu: {0} — her gün %2 büyür!", Ft(e.taxDebt)));
                    y.SatirBasla();
                    y.Dugme(Dil.F("Vergi borcunu öde ({0})", Ft(e.taxDebt)), () => e.PayDebt(), true, "vurgu");
                    y.SatirBitir();
                }

                YaklasanOdemeler(e, dun);
                ui.FaturaIslemleri(y);

                y.Bolum(Dil.L("Bugün ve dün"), Dil.L("Teslimat kârı = komisyon + teslimat ücreti − kurye ödemeleri − boost. Net kâr = teslimat kârı − diğer giderler + diğer gelirler."));
                DonemTablosu(e.Today, Dil.L("Bugün"), dun, Dil.L("Dün"));
                y.SatirBasla();
                if (!string.IsNullOrEmpty(e.LastDailyReport))
                    y.Dugme(Dil.L("Dünün raporu"), () => EventManager.I.Push(new GameEvent(e.LastDailyReportTitle, e.LastDailyReport)), true, "kucuk-dg");
                if (!string.IsNullOrEmpty(e.LastWeeklyReport))
                    y.Dugme(Dil.L("Geçen haftanın raporu"), () => EventManager.I.Push(new GameEvent(e.LastWeeklyReportTitle, e.LastWeeklyReport)), true, "kucuk-dg");
                y.SatirBitir();

                y.Bolum(Dil.L("Ayrıntılar"));
                ui.FaturaAyrintisi(y);
                Kredi(e);
                YatirimBolumu();
                IsletmeGiderleriBolumu(e);
            }

            readonly System.Collections.Generic.List<(string ad, string ne, int gun, long tutar, Color? renk, string ipucu)> odemeler =
                new System.Collections.Generic.List<(string, string, int, long, Color?, string)>();

            static string GunYazi(int g) => g < 0 ? Dil.F("{0} gün geç", -g) : g == 0 ? Dil.L("bugün") : g == 1 ? Dil.L("yarın") : Dil.F("{0} gün", g);

            /// <summary>u283: kasadan çıkacak paralar tek tabloda, en yakını üstte: fatura, gece giderleri, kurye ödemeleri, kredi taksiti, vergi.</summary>
            void YaklasanOdemeler(EconomyManager e, PeriodStats dun)
            {
                var clock = GameClock.I;
                odemeler.Clear();
                var f = Faturalar.Etkin ? Faturalar.I : null;
                if (f != null)
                {
                    var s = f.Siradaki;
                    if (s != null)
                    {
                        int g = f.KalanGun(s);
                        odemeler.Add((s.ad, GunYazi(g), g, s.Kalan, g <= 0 ? U.Kotu : g <= 2 ? U.Uyari : (Color?)null, s.aciklama));
                    }
                    if (f.Ozgur && f.BirikenIsletme > 0)
                    {
                        int g = Mathf.Max(0, f.SonrakiIsletmeGunu - clock.CompanyDay);
                        odemeler.Add((Dil.L("İşletme faturası"), GunYazi(g), g, f.BirikenIsletme, null,
                                      Dil.L("Kira, abonelikler, sigorta ve işletme kalemleri her gece gidere yazılır (kâr ve vergi aynı) ama kasadan haftalık faturayla çıkar.")));
                    }
                }
                if (f == null || !f.Ozgur)
                {
                    IsletmeGiderleri.Hesapla((dun ?? e.Today).courierPay, (dun ?? e.Today).DeliveryProfit, out _, out long isletme, out _, out _, out _);
                    long sabit = isletme + (UpgradeManager.I != null ? UpgradeManager.I.TotalDailyCost : 0);
                    if (sabit > 0)
                        odemeler.Add((Dil.L("Gece giderleri"), Dil.L("bu gece"), 0, sabit, null,
                                      Dil.L("Günlük sabit gider: her gece kesilen işletme giderleri (aşağıda kalem kalem) ve geliştirmelerin günlük işletme bedeli.")));
                }
                long bakiye = e.TotalCourierBalances;
                if (bakiye > 0)
                {
                    int d = clock.Day;
                    while (clock.DayOfMonthOf(d) != 15 && !clock.IsLastDayOfMonth(d)) d++;
                    odemeler.Add((Dil.L("Kurye hesap kesimi"), GunYazi(d - clock.Day), d - clock.Day, bakiye, null,
                                  Dil.L("Kurye kazançları hesaplarında birikir; ayın 15'i ve son günü kasandan ödenir.")));
                }
                if (e.Payouts.Count > 0)
                {
                    int en = int.MaxValue;
                    foreach (var p in e.Payouts) en = Mathf.Min(en, p.payDay);
                    odemeler.Add((Dil.L("Yatacak kurye ödemeleri"), GunYazi(en - clock.Day), en - clock.Day, e.TotalPendingPayouts, null,
                                  Dil.F("{0} ödeme", e.Payouts.Count)));
                }
                var loan = FamilyLoan.I;
                if (loan != null && !loan.Finished && !loan.Failed && loan.NextDue != null)
                {
                    int g = loan.DaysUntil(loan.NextDue);
                    odemeler.Add((Dil.L("Kredi taksiti"), GunYazi(g), g, loan.NextDue.Remaining, g <= 7 ? U.Uyari : (Color?)null, loan.NextDue.DueText));
                }
                if (f == null && e.TahminiGeciciVergi > 0)
                {
                    string tarih = EconomyManager.SiradakiVergiTarihi(clock.Month);
                    int kes = tarih.IndexOf(" (");
                    odemeler.Add((Dil.L("Geçici vergi"), kes > 0 ? tarih.Substring(0, kes) : tarih, 999, e.TahminiGeciciVergi, null, tarih));
                }
                odemeler.Sort((a, b) => a.gun.CompareTo(b.gun));

                y.Bolum(Dil.L("Yaklaşan ödemeler"), Dil.L("Kasadan çıkacak paralar, en yakını üstte. Ayrıntısı satırın üstüne gelince."));
                if (odemeler.Count == 0) { y.Yazi(Dil.L("Yakında ödeme yok."), "bos-durum"); return; }
                y.Tablo(new[] { Dil.L("Ödeme"), Dil.L("Ne zaman"), Dil.L("Tutar") }, true);
                foreach (var o in odemeler)
                    y.Tablo(new[] { o.ad, o.ne, Ft(o.tutar) }, false, null, new Color?[] { null, o.renk, o.renk }, o.ipucu);
            }

            /// <summary>Yatırım turları (Yatirim.cs): pay, aktif hedef ve ilerleme.</summary>
            void YatirimBolumu()
            {
                var yt = Yatirim.I;
                if (yt == null) return;
                // u282: kapalı bölüm (başlıkta payın ya da aktif hedefin kalan günü); yönetim kurulu baskısı kapalıyken de görünür
                string sag = yt.hedefAktif && yt.AktifTur != null ? Dil.F("{0} hedefi · {1} gün", yt.AktifTur.ad, yt.KalanGun) : Dil.F("payın %{0:0}", yt.pay * 100f);
                bool ac = y.KatlanirBasla("finans-yatirim", Dil.L("Yatırım turları"), sag,
                        Dil.L("Şirket büyüyünce yatırımcılar teklif getirir: para karşılığında şirketin bir payı ve süreli büyüme hedefleri. ") +
                        Dil.L("Hedefi tutturursan sonraki tur daha iyi gelir; tutturamazsan yönetim kurulu baskısı başlar ve sonraki tur ucuzlar. ") +
                        Dil.L("Şirketi satınca marka puanı, şirket değerinin sana düşen payından hesaplanır."));
                if (ac) YatirimIci(yt);
                y.KatlanirBitir();
                if (yt.baski > 0) y.Uyari(Dil.F("Yönetim kurulu baskısı: {0} kez hedef tutmadı.", yt.baski));
            }

            void YatirimIci(Yatirim yt)
            {
                y.KV(Dil.L("Kurucu payın"), $"%{yt.pay * 100f:0}" + (yt.toplamYatirim > 0 ? Dil.F(" · alınan yatırım {0}", Ft(yt.toplamYatirim)) : ""));
                if (yt.tamamlanan > 0)
                    y.KV(Dil.L("Yatırımcı temettüsü"), Dil.F("bugün {0} · toplam {1}", Ft(yt.BugunTemettu), Ft(yt.ToplamTemettu)));   // dünkü faaliyet kârından, Yatirim.Temettu
                if (yt.hedefAktif && yt.AktifTur != null)
                {
                    var t = yt.AktifTur;
                    y.KV(Dil.F("{0} hedefi", t.ad), Dil.F("{0} gün kaldı", yt.KalanGun), yt.KalanGun < 10 ? U.Uyari : (Color?)null);
                    var h = StatsHistory.I != null ? StatsHistory.I.Days : null;
                    float ort = 0f; int n = 0;
                    if (h != null) for (int i = Mathf.Max(0, h.Count - 7); i < h.Count; i++) { ort += h[i].deliveries; n++; }
                    ort = n > 0 ? ort / n : 0f;
                    int ilce = CityMap.I != null ? CityMap.I.UnlockLevel : 1;
                    int abone = Abonelik.I != null ? Abonelik.I.Abone : 0;
                    if (yt.IlceHedefiVar) y.Cubuk(Dil.L("Açık bölge"), Mathf.Clamp01(ilce / (float)yt.HedefIlce), yt.IlceTamam(t) ? U.Iyi : U.Uyari, $"{ilce}/{yt.HedefIlce}");
                    y.Cubuk(Dil.L("Günlük teslimat"), Mathf.Clamp01(ort / Mathf.Max(1, yt.HedefTeslimat)), yt.TeslimatTamam(t) ? U.Iyi : U.Uyari, $"{ort:0}/{yt.HedefTeslimat}");
                    if (yt.HedefAbone > 0) y.Cubuk(Dil.L("Abone"), Mathf.Clamp01(abone / (float)yt.HedefAbone), yt.AboneTamam(t) ? U.Iyi : U.Uyari, $"{abone}/{yt.HedefAbone}");
                }
                else y.Kucuk(yt.Durum + ".");
            }

            void Kredi(EconomyManager e)
            {
                var loan = FamilyLoan.I;
                if (loan == null) return;
                var sonraki = loan.NextDue;
                // u282: kapalı bölüm; başlıkta sıradaki taksit ve kalan gün (taksite 7 gün ve az kaldıysa ilk görüşte açık)
                string sag = loan.Finished ? Dil.L("ödendi") : sonraki != null ? Dil.F("{0} · {1} gün", Ft(sonraki.Remaining), loan.DaysUntil(sonraki)) : null;
                bool yakin = sonraki != null && !loan.Finished && loan.DaysUntil(sonraki) <= 7;
                bool ac = y.KatlanirBasla("finans-kredi", Dil.F("Kurulum kredisi ({0})", FamilyLoan.Banka), sag,
                        Dil.L("Kredi taksiti gider değildir, vergiden düşülmez (faiz taksitlerin içinde). Erken ödemek taksiti kapatır; ama kasada kötü günler için yedek bırak."), yakin);
                if (ac) KrediIci(e, loan, sonraki);
                y.KatlanirBitir();
            }

            void KrediIci(EconomyManager e, FamilyLoan loan, Installment sonraki)
            {
                if (loan.Finished)
                {
                    y.Yazi(Dil.F("Kredi faiziyle tamamen ödendi ({0}). Şirket artık kimseye borçlu değil.", Ft(loan.Toplam)), "kucuk");
                    return;
                }
                if (loan.Failed) y.Uyari(Dil.L("Kredi ödenemedi, banka geri çağırdı ve şirket kapandı (test modunda devam ediyorsun)."));
                y.KutularBasla();
                y.Kutu(Dil.L("Kalan"), Ft(loan.Remaining), Dil.F("toplam {0}", Ft(loan.Toplam)), null,
                       Dil.F("Çekilen {0} + faiz {1}. Bugüne kadar ödenen {2}.", Ft(loan.principal), Ft(loan.Faiz), Ft(loan.TotalPaid)));
                if (sonraki != null)
                {
                    int gun = loan.DaysUntil(sonraki);
                    y.Kutu(Dil.L("Sıradaki taksit"), Ft(sonraki.Remaining), Dil.F("{0} · {1} gün", sonraki.DueText, gun), null, null, gun <= 7 ? U.Uyari : (Color?)null);
                }
                y.Kutu(Dil.L("Kredi notu"), $"{loan.Trust}/{loan.maxTrust}", null, loan.Trust < loan.maxTrust / 2 ? U.Uyari : (Color?)null,
                       Dil.L("Taksitleri vadesinde ödedikçe yükselir, kaçırınca düşer."));
                y.KutularBitir();
                y.Cubuk(Dil.L("Ödenen"), loan.TotalPaid / (float)Mathf.Max(1L, loan.Toplam), new Color(0.35f, 0.8f, 0.5f),
                        $"%{loan.TotalPaid * 100f / Mathf.Max(1L, loan.Toplam):0}");
                y.AcilirBaslik(Dil.L("Taksit planı"), Dil.F("{0} taksit", loan.Schedule.Count), null, taksitPlani, () => taksitPlani = !taksitPlani);
                if (taksitPlani)
                    foreach (var t in loan.Schedule)
                    {
                        string durum = t.closed ? (t.Remaining == 0 ? Dil.L("ödendi") : Dil.L("kaçırıldı")) : Dil.F("{0} gün", loan.DaysUntil(t));
                        y.Tablo(new[] { t.DueText, Ft(t.amount), durum }, false, null,
                                new Color?[] { null, null, t.closed ? (t.Remaining == 0 ? U.Iyi : U.Kotu) : loan.DaysUntil(t) <= 7 ? U.Uyari : (Color?)null });
                    }
                if (sonraki != null && !loan.Failed)
                {
                    y.SatirBasla();
                    long taksit = sonraki.Remaining;
                    y.Dugme(Dil.F("Taksiti öde ({0})", Ft(taksit)), () => loan.Pay(taksit), e.money >= taksit, "kucuk-dg");
                    y.Dugme(Dil.F("{0} erken öde", Ft(50000)), () => ui.ConfirmIfExpensive(50000, Dil.L("Krediye erken ödeme"),
                            Dil.F("{0} kredisine {1} erken ödensin mi? Serbest kasan {2}.", FamilyLoan.Banka, Ft(50000), Ft(EconomyManager.I.FreeCash)),
                            () => loan.Pay(50000)), e.money >= 50000, "kucuk-dg");
                    long kalan = loan.Remaining;
                    y.Dugme(Dil.F("Tamamını öde ({0})", Ft(kalan)), () => loan.Pay(kalan), e.money >= kalan, "kucuk-dg");
                    y.SatirBitir();
                }
            }

            /// <summary>Şirket büyüdükçe artan günlük giderler (IsletmeGiderleri.cs): kalem kalem, tavanla birlikte.</summary>
            void IsletmeGiderleriBolumu(EconomyManager e)
            {
                var dun = e.Yesterday ?? e.Today;
                var kalemler = IsletmeGiderleri.Hesapla(dun.courierPay, dun.DeliveryProfit, out long tam, out long kesilen, out long tavan,
                                                        out float oran, out string neden);
                // u282: kapalı bölüm; başlıkta bu gece kesilecek toplam
                bool ac = y.KatlanirBasla("finans-isletme", Dil.L("İşletme giderleri (günlük)"),
                        kalemler.Count > 0 ? Dil.F("bu gece {0}", Ft(kesilen)) : Dil.L("yok"),
                        Dil.L("Şirket büyüdükçe artan sabit giderler; her gece kesilir. 10 kurye ve tek bölgeye kadar yok. ") +
                        Dil.L("Bölge operasyonu (her yeni bölgede saha ekibi ve depo), filo sorumluluk sigortası (11. kuryeden sonra), ") +
                        Dil.L("yönetim ve İK (15. kuryeden sonra, ekip büyüdükçe pahalanır), kurye sosyal katkısı (21+ kuryede kurye ödemelerinin %3'ü, 36+ kuryede %6'sı).\n\n") +
                        Dil.F("Tavan: toplam, son 7 günün ortalama teslimat kârının %{0:0}'ini geçmez; fiyat savaşı sürerken ", IsletmeGiderleri.NormalTavan * 100f) +
                        Dil.F("%{0:0}'sini, son 7 gün zarardaysa %{1:0}'ini. Şirket tek seferde batmasın diye.", IsletmeGiderleri.SavasTavani * 100f, IsletmeGiderleri.ZararTavani * 100f));
                if (ac) IsletmeGiderleriIci(kalemler, tam, kesilen, tavan, oran, neden);
                y.KatlanirBitir();
            }

            void IsletmeGiderleriIci(System.Collections.Generic.List<IsletmeGiderleri.Kalem> kalemler, long tam, long kesilen, long tavan, float oran, string neden)
            {
                if (kalemler.Count == 0)
                {
                    y.Kucuk(Dil.L("Şirket henüz küçük: işletme gideri yok (11. kurye ya da 2. bölgeyle başlar)."));
                    return;
                }
                foreach (var k in kalemler)
                {
                    y.KV(k.ad, Ft(k.kesilen) + (k.kesilen < k.tam ? Dil.F(" (tamamı {0})", Ft(k.tam)) : ""));
                    y.Yardim(k.aciklama);
                }
                y.KV(Dil.L("Toplam (bu gece kesilecek)"), Ft(kesilen), U.Uyari);
                if (kesilen < tam)
                    y.Not(Dil.F("Tavan devrede: teslimat kârının %{0:0}'i ({1}){2}. Tamamı {3} olurdu.", oran * 100f, Ft(tavan), (neden.Length > 0 ? " · " + neden : ""), Ft(tam)));
            }

            void Odemeler(EconomyManager e)
            {
                y.Bolum(Dil.L("Kurye ödemeleri"), Dil.L("Kurye kazançları hesaplarında birikir; ayın 15'i ve son günü kasandan ödenir.") + "\n\n" +
                         Dil.L("Bahşişler dahildir. Hesap gece kesilir, 1–2 iş günü içinde kasadan ödenir. Kuryeler istedikleri gün hesaplarının %80'ini ") +
                         Dil.L("erken çekebilir (2–3 iş günü). ") + (Sade.NakitBorcu
                             ? Dil.F("Nakit siparişlerde kurye parayı şirkete borçlanır: üzerindeki nakit {0}'ı geçemez, ", Ft(Courier.CashLimit)) +
                               Dil.L("ay sonuna kadar keep cash (hesabın en fazla %80'iyle mahsup) ya da offload (kartla ödeme) ile kapatılır.")
                             : Dil.L("Nakit siparişlerin parası doğrudan kasana girer.")));
                y.KutularBasla();
                y.Kutu(Dil.L("Hesaplarda"), Ft(e.TotalCourierBalances), Dil.F("kesim {0}", e.NextCutText));
                y.Kutu(Dil.L("Yatacak"), Ft(e.TotalPendingPayouts), Dil.F("{0} ödeme", e.Payouts.Count));
                if (Sade.NakitBorcu || e.TotalCashHeld > 0) y.Kutu(Dil.L("Kuryelerdeki nakit"), Ft(e.TotalCashHeld), Dil.L("şirkete borçları"));
                if (e.depositsHeld > 0) y.Kutu(Dil.L("Depozitolar"), Ft(e.depositsHeld), Dil.L("iade borcu"), null, Dil.L("Gelir değil: ekipmanı iade eden kuryeye geri ödenir."));
                y.KutularBitir();
                y.Bolum(Dil.L("Yatacak ödemeler"));
                if (e.Payouts.Count == 0) y.Yazi(Dil.L("Yatacak ödeme yok."), "bos-durum");
                else
                {
                    y.KartBasla();   // u312: tablo kartta
                    y.Tablo(new[] { Dil.L("Kurye"), Dil.L("Tutar"), Dil.L("Gün") }, true);   // u322: "Yatacağı gün" 66 px'lik hücreye sığmayıp "Tutar"a giriyordu (bölüm başlığı zaten "Yatacak ödemeler")
                    foreach (var p in e.Payouts)
                        y.Tablo(new[] { p.courierName + (p.early ? Dil.L(" (erken)") : ""), Ft(p.amount), GameClock.I.DateOf(p.payDay).Split(',')[0] });
                    y.KartBitir();
                }
            }

            /// <summary>
            /// u312: hesap hareketleri güne göre gruplu tablo: gün başlığı, her satırda açıklama ve saat; girişler yeşil, çıkışlar
            /// kırmızı nokta (eskiden 25 satırlık düz yazı listesi). Kayıt satırı "12 Mart 14:30  metin" biçiminde (EconomyManager.Log).
            /// </summary>
            void Hareketler(EconomyManager e)
            {
                y.Bolum(Dil.L("Hesap hareketleri"), Dil.L("Son 40 hareket, en yenisi üstte."));
                if (e.Ledger.Count == 0) { y.Yazi(Dil.L("Henüz hareket yok."), "bos-durum"); return; }
                string sonGun = null;
                y.KartBasla();
                for (int i = 0; i < Mathf.Min(40, e.Ledger.Count); i++)
                {
                    string satir = e.Ledger[i];
                    int ayrac = satir.IndexOf("  ", System.StringComparison.Ordinal);
                    string zaman = ayrac > 0 ? satir.Substring(0, ayrac) : "";
                    string metin = ayrac > 0 ? satir.Substring(ayrac + 2) : satir;
                    int bosluk = zaman.LastIndexOf(' ');
                    string gun = bosluk > 0 ? zaman.Substring(0, bosluk) : zaman;
                    string saat = bosluk > 0 ? zaman.Substring(bosluk + 1) : "";
                    if (gun != sonGun)
                    {
                        y.Tablo(new[] { gun, "" }, true);
                        sonGun = gun;
                    }
                    Color nokta = metin.StartsWith("+") ? U.Iyi : metin.StartsWith("−") || metin.StartsWith("-") ? U.Kotu : U.Soluk;
                    y.Tablo(new[] { metin, saat }, false, nokta, new Color?[] { null, U.Soluk });
                }
                y.KartBitir();
            }

            void Vergi(EconomyManager e, GameClock clock)
            {
                long vergilenen = System.Math.Max(0L, e.Year.Profit);
                long tahmin = EconomyManager.ProgressiveTax(vergilenen);
                y.KutularBasla();
                y.Kutu(Dil.F("{0} kârı", clock.Year), Ft(e.Year.Profit), Dil.F("{0}. gün", clock.CompanyDay), MoneyColor(e.Year.Profit),
                       Dil.L("1 Ocak – 31 Aralık. Yıl sonunda kâr üzerinden kademeli vergi ödenir."));
                y.Kutu(Dil.L("Tahmini vergi"), Ft(tahmin), Dil.F("ortalama %{0:0.0}", EconomyManager.EffectiveTaxRate(vergilenen) * 100f), null,
                       EconomyManager.TaxBracketText);
                y.Kutu(Dil.L("Ödenen geçici"), Ft(e.GeciciVergiOdenen), Dil.L("bu yıl"));
                y.Kutu(Dil.L("Sıradaki geçici"), Ft(e.TahminiGeciciVergi), EconomyManager.SiradakiVergiTarihi(clock.Month), U.Uyari,
                       Dil.L("Kademeli vergi 3 ayda bir peşin istenir (31 Mart, 30 Haziran, 30 Eylül): yılbaşından bu yana kârın vergisi − bu yıl ödenen. ") +
                       Dil.L("Yıl sonunda kesin hesap yapılır: kalan fark ödenir, fazlası iade edilir. Ertelemek %10 ceza ve günlük %2 faiz getirir."));
                y.KutularBitir();
                y.Bolum(Dil.F("Bu vergi yılı · {0}", clock.Year));
                DonemTablosu(e.Year, Dil.L("Bu yıl"), null, null);
                if (!string.IsNullOrEmpty(e.LastTaxSummary))
                {
                    // u312: geçmiş dönemin uzun özeti kapalı bölümde
                    if (y.KatlanirBasla("finans-vergi-son", Dil.L("Son vergi dönemi"))) y.Kucuk(e.LastTaxSummary);
                    y.KatlanirBitir();
                }
            }

            /// <summary>
            /// Gelir-gider tablosu: bir ya da iki dönem yan yana (bugün | dün). Satırlar: teslimat, gelir, kurye ödemesi, teslimat kârı,
            /// paket başı kâr, diğer giderler, diğer gelir, net kâr. Diğer giderlerin kalemleri satırın ipucunda.
            /// </summary>
            void DonemTablosu(PeriodStats a, string aAd, PeriodStats b, string bAd)
            {
                bool iki = b != null;
                string[] Satir(string ad, System.Func<PeriodStats, string> f) => iki ? new[] { ad, f(a), f(b) } : new[] { ad, f(a) };
                y.Tablo(iki ? new[] { "", aAd, bAd } : new[] { "", aAd }, true);
                y.Tablo(Satir(Dil.L("Teslimat"), s => s.deliveries.ToString()));
                y.Tablo(Satir(Dil.L("Gelir (komisyon + ücret)"), s => Ft(s.commission + s.fees)));
                y.Tablo(Satir(Dil.L("Kurye ödemesi ve boost"), s => "−" + Ft(s.courierPay + s.boosts)));
                // u283: paket başı kâr ayrı satır değil: teslimat kârı satırının ipucunda
                y.Tablo(Satir(Dil.L("Teslimat kârı"), s => Ft(s.DeliveryProfit)), false, null, Renkler(iki, s => s.DeliveryProfit, a, b),
                        Dil.L("Paket başı kâr") + ": " + aAd + " " + (a.deliveries > 0 ? Ft(a.DeliveryProfit / a.deliveries) : "–") +
                        (iki ? " · " + bAd + " " + (b.deliveries > 0 ? Ft(b.DeliveryProfit / b.deliveries) : "–") : ""));
                y.Tablo(Satir(Dil.L("Diğer giderler"), s => s.OtherExpenses + s.rewards > 0 ? "−" + Ft(s.OtherExpenses + s.rewards) : "–"), false, null, null,
                        Dil.L("Geliştirme, işletme, ekipman, maaş, bölge, sözleşme, iade… · ") + aAd + ": " + Kalemler(a) + (iki ? " · " + bAd + ": " + Kalemler(b) : ""));
                if (a.otherIncome > 0 || (iki && b.otherIncome > 0))
                    y.Tablo(Satir(Dil.L("Diğer gelir"), s => s.otherIncome > 0 ? "+" + Ft(s.otherIncome) : "–"), false, null, null,
                            Dil.L("Kilometre taşı ödülleri, sigorta komisyonu, kurye kesintileri."));
                if (a.penalties > 0 || (iki && b.penalties > 0))
                    y.Tablo(Satir(Dil.L("Cezalar"), s => s.penalties > 0 ? "−" + Ft(s.penalties) : "–"), false, null, null, Dil.L("Vergi cezası ve faizi (vergiden düşülmez)."));
                y.Tablo(Satir(Dil.L("Net kâr"), s => Ft(s.Profit - s.penalties)), false, null, Renkler(iki, s => s.Profit - s.penalties, a, b));
            }

            static Color?[] Renkler(bool iki, System.Func<PeriodStats, long> f, PeriodStats a, PeriodStats b) =>
                iki ? new Color?[] { null, MoneyColor(f(a)), MoneyColor(f(b)) } : new Color?[] { null, MoneyColor(f(a)) };

            static string Kalemler(PeriodStats s)
            {
                string liste = "";
                for (int i = 0; i < s.byCategory.Length; i++)
                    if (s.byCategory[i] > 0) liste += (liste.Length > 0 ? ", " : "") + $"{PeriodStats.CategoryNames[i]} {Ft(s.byCategory[i])}";
                if (s.rewards > 0) liste += (liste.Length > 0 ? ", " : "") + Dil.F("hedef ödülleri {0}", Ft(s.rewards));
                return liste.Length > 0 ? liste : "yok";
            }

            readonly System.Collections.Generic.List<string> planAdlari = new System.Collections.Generic.List<string>();

            void Sigorta(EconomyManager e)
            {
                y.KartBasla();
                y.Baslik(Dil.L("Sigorta ortaklığı"));
                y.Yardim(Dil.L("Kuryeler sigorta yaptırmak zorunda değil. Yaptırmak isteyenler şirketin anlaşmalı sigortacısı üzerinden yaptırır, ") +
                         Dil.L("haftalık primden şirket komisyon alır. Dışarıdan sigortalı kuryeler zamanla anlaşmaya geçebilir."));
                var p = e.Plan;
                int sigortali = 0, anlasmali = 0;
                long haftalik = 0;
                foreach (var c in CourierManager.I.Couriers)
                {
                    if (!c.insured) continue;
                    sigortali++;
                    if (c.insuredViaCompany) { anlasmali++; haftalik += GameData.Round10(c.CurrentPremium * p.commission); }
                }
                // u282: durum hap satırında (ayrıntısı ipucunda), her plan tek satır: düğme + kısa bilgi, açıklaması ? rozetinde
                y.HapSatirBasla();
                y.Hap(p.name, "iyi");
                y.Hap(Dil.F("sigortalı {0}/{1}", sigortali, CourierManager.I.Couriers.Count), null, Dil.F("anlaşma üzerinden {0}", anlasmali));
                y.Hap(Dil.F("haftalık ~{0}", Ft(haftalik)), null, Dil.F("haftalık komisyon ~{0} · bugüne kadar {1}", Ft(haftalik), Ft(e.insuranceIncomeTotal)));
                y.HapSatirBitir();
                for (int i = 0; i < EconomyManager.InsurancePlans.Length; i++)
                {
                    var pl = EconomyManager.InsurancePlans[i];
                    int idx = i;
                    bool secili = e.insurancePlan == i;
                    y.SatirBasla();
                    y.Dugme((secili ? "✓ " : "") + pl.name, () => { if (!secili) e.SetInsurancePlan(idx); },
                            secili || e.CanChangeInsurancePlan, secili ? "kucuk-dg vurgu" : "kucuk-dg");   // dil:yok (USS sınıfı)
                    y.Kucuk(i == 0 ? "" : Dil.F("prim {0}/hafta · pay %{1:0}", Ft(pl.premium), pl.commission * 100f));
                    y.Yardim(pl.desc);
                    y.SatirBitir();
                }
                if (!e.CanChangeInsurancePlan)
                    y.Kucuk(Dil.F("Anlaşma {0} günde bir değiştirilebilir ({1}).", EconomyManager.InsurancePlanCooldownDays, GameClock.I.DateOf(e.insurancePlanChangeDay + EconomyManager.InsurancePlanCooldownDays)));
                y.KartBitir();
            }

            void KilometreTaslari()
            {
                var ms = Milestones.I;
                if (ms == null) return;
                // u312: "Göster / Gizle" düğmesi yerine katlanır bölüm (başlıkta ulaşılan / toplam)
                bool ac = y.KatlanirBasla("finans-kilometre", Dil.L("Kilometre taşları"), $"{ms.ReachedCount} / {ms.Defs.Count}");
                if (ac)
                foreach (var m in ms.Defs)
                {
                    string odul = m.RewardText;
                    if (ms.IsReached(m.id))
                        y.Yazi($"✓ {m.title} — {ms.ReachedDate(m.id)}" + (odul.Length > 0 ? Dil.F(" · ödül alındı: {0}", odul) : ""), null, U.Iyi);
                    else
                    {
                        string ilerleme = m.progress != null ? m.progress() : "";
                        y.Kucuk($"{m.title}" + (string.IsNullOrEmpty(ilerleme) ? "" : $" ({ilerleme})") + (odul.Length > 0 ? Dil.F(" · ödül: {0}", odul) : ""));
                    }
                }
                y.KatlanirBitir();
            }
        }
    }
}
