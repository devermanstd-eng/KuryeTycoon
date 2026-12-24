using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Krem arayüz: İşletme › Kendi işlerin. Market (kendi depon) ve Mutfak (sanal markaların) aynı düzende: solda reyon ya da marka
    /// satırları, sağda bugünün özeti ve ana düğme. Kapalıyken sağda açılış bedeli ve kilit nedeni. Veri ve işlemler DarkStore, SanalMutfak.
    /// Ortak parçalar: KremBilesen.cs. Stil: Resources/UI/Arayuz/Krem/KendiIslerKrem.uss.
    /// </summary>
    public partial class GameUI
    {
        static UiSekme KendiIslerKremKur() => new KendiIslerKrem();

        class KendiIslerKrem : KremSekmeB
        {
            int is_;   // 0 market, 1 mutfak
            K.SecenekP isSec;
            Label yer;
            Button harita;

            // ---- market
            class Reyon { public VisualElement kok; public Label ad, miktar, yuzde; public K.CubukP cubuk; public K.SecenekP cesit; public K.AlP al; }
            readonly List<Reyon> reyonlar = new List<Reyon>();
            VisualElement reyonKap, otoKart, bosKap;
            K.AnahtarP oto;
            K.AdimP otoHedef;

            // ---- mutfak
            class MarkaSatiri { public K.SatirP s; public VisualElement simge; public Label siparis, satis; public K.CubukP cubuk; public K.AlP al; public SanalMutfak.MarkaDurum m; }
            VisualElement markaKap;
            U.Liste<int, SanalMutfak.MarkaDurum, MarkaSatiri> markalar;
            K.SayiSimgeP kapali;

            // ---- sağ
            KB.BaslikP bas;
            string soruMetni = "";
            K.SayiP s1, s2;
            readonly KB.BilgiP[] bilgi = new KB.BilgiP[4];
            Label kilit;
            K.AlP al, al2;
            Action alTik, al2Tik;

            protected override void Kur()
            {
                var (sol, sag) = K.IkiBolme(kok);
                var ust = K.Sira(sol, "ki-ust");
                isSec = K.Secenek(ust, new[] { Dil.L("Market"), Dil.L("Mutfak") }, () => is_, v => { is_ = v; Hemen(); });
                yer = K.Yazi(ust, "", "k-soluk", "k-tek", "k-esnek", "k-ara", "ki-yer");
                harita = K.Dugme(ust, Dil.L("Haritada"), HaritadaGoster, "k-ara");

                var kaydir = K.Kaydir(sol);
                reyonKap = K.Kolon(kaydir.contentContainer);
                for (int a = 0; a < DarkStore.Aisles; a++) reyonlar.Add(ReyonKur(reyonKap, a));
                markaKap = K.Kolon(kaydir.contentContainer);
                markalar = new U.Liste<int, SanalMutfak.MarkaDurum, MarkaSatiri>(markaKap, m => m.no, _ => MarkaKur(), r => r.s.kok, MarkaYaz);
                bosKap = K.Kolon(kaydir.contentContainer, "ki-bos");
                kapali = K.BosDurum(bosKap, "koli", "");

                otoKart = K.Kart(sol, "k-serit", "ki-oto");
                K.Simge(otoKart, "cark", 27f);
                K.Yazi(otoKart, Dil.L("Her sabah kendi dolsun"), "k-tek", "k-esnek", "k-ara");
                ui.Ipucu(otoKart, () => DarkStore.I == null ? null : Dil.F("Her sabah reyonları %{0:0}'e tamamla (serbest kasadan)", DarkStore.I.restockTarget * 100f));
                otoHedef = K.Adim(otoKart, null, () => Dil.Yuzde(Dil.F("hedef %{0:0}", (DarkStore.I != null ? DarkStore.I.restockTarget : 0f) * 100f)),
                                  d => { if (DarkStore.I != null) DarkStore.I.restockTarget = Mathf.Clamp(Mathf.Round(DarkStore.I.restockTarget * 20f + d) / 20f, 0.4f, 1f); });
                otoHedef.kok.AddToClassList("ki-hedef");
                oto = K.Anahtar(otoKart, () => DarkStore.I != null && DarkStore.I.autoRestock, v => { DarkStore.I.autoRestock = v; Hemen(); });
                oto.kok.AddToClassList("k-ara");

                bas = KB.Baslik(sag, "koli", 50f);
                K.Soru(bas.sag, () => soruMetni);
                var say = K.Sayilar(sag);
                say.AddToClassList("ki-sayilar");
                s1 = K.BuyukSayi(say, "");
                s2 = K.BuyukSayi(say, "");
                K.Cizgi(sag);
                for (int i = 0; i < bilgi.Length; i++) bilgi[i] = KB.Bilgi(sag, "para", "");
                sag = K.Altlik(sag);
                kilit = K.Yazi(sag, "", "k-vur", "k-sar", "ki-kilit");
                al = K.Al(sag, () => alTik?.Invoke(), true);
                al.yazi.AddToClassList("k-tek");
                al2 = K.Al(sag, () => al2Tik?.Invoke());
                al2.kok.AddToClassList("ki-ikinci");
                al2.yazi.AddToClassList("k-tek");
            }

            public override void Acildi()
            {
                base.Acildi();
                IstekBak();
                KilitliyseCik();
            }

            /// <summary>Menüsü henüz açılmamışsa (şeritte sekmesi yok) pencere hiç gösterilmez, Dükkanlar açılır.</summary>
            bool KilitliyseCik()
            {
                bool acik = TabOpen(Tab.KendiIsler);
                kok.style.visibility = acik ? Visibility.Visible : Visibility.Hidden;
                if (!acik) ui.tab = Tab.Dukkanlar;
                return !acik;
            }

            void IstekBak()
            {
                if (ui.KremIstekAl(Tab.Market)) is_ = 0;
                else if (ui.KremIstekAl(Tab.Mutfak)) is_ = 1;
            }

            void HaritadaGoster()
            {
                var ds = DarkStore.I;
                var sm = SanalMutfak.I;
                Shop s = is_ == 0 ? ds != null && ds.IsOpen ? ds.shop : null : sm != null && sm.IsOpen ? sm.Acik[0].shop : null;
                if (s == null || MapCamera.I == null) return;
                MapCamera.I.FocusOn(s.tile, 0.75f);
                ui.panelOpen = false;
            }

            void BilgiYaz(int i, string simge, string ad, string deger, string ton = null, string ipucu = null)
            {
                U.Goster(bilgi[i].kok, deger != null);
                if (deger == null) return;
                K.SimgeAyarla(bilgi[i].simge, simge);
                U.Metin(bilgi[i].ad, ad);
                bilgi[i].Ayarla(deger, ton);
                bilgi[i].ipucu = ipucu;
            }

            protected override void Guncelle(bool agir)
            {
                if (KilitliyseCik()) return;
                IstekBak();
                isSec.Yenile();
                var ds = DarkStore.I;
                var sm = SanalMutfak.I;
                if (ds == null || sm == null) return;
                bool market = is_ == 0, acik = market ? ds.IsOpen : sm.IsOpen;
                U.Goster(reyonKap, market && acik);
                U.Goster(markaKap, !market && acik);
                U.Goster(bosKap, !acik);
                U.Goster(otoKart, market && acik);
                U.Goster(harita, acik);
                if (market) { if (acik) MarketYaz(ds); else MarketKapali(ds); }
                else if (acik) MutfakYaz(sm);
                else MutfakKapali(sm);
            }

            // ================================================================== market

            Reyon ReyonKur(VisualElement ust, int a)
            {
                var r = new Reyon { kok = K.Kart(ust, "ki-reyon") };
                r.ad = K.Yazi(r.kok, DarkStore.AisleNames[a], "k-orta", "k-tek", "ki-ad");
                var o = K.Kolon(r.kok, "k-esnek");
                r.cubuk = K.Cubuk(o);
                var alt = K.Sira(o, "pk-cubuk-alt");
                r.miktar = K.Yazi(alt, "", "k-soluk", "k-tek");
                r.yuzde = K.Yazi(alt, "");
                r.cesit = K.Secenek(r.kok, new[] { DarkStore.AssortNames[1], DarkStore.AssortNames[2], DarkStore.AssortNames[3] },
                                    () => DarkStore.I != null ? DarkStore.I.assortment[a] - 1 : 0, v => { DarkStore.I.SetAssortment(a, v + 1); Hemen(); });
                r.cesit.kok.AddToClassList("ki-cesit");
                for (int lv = 1; lv <= 3; lv++)
                {
                    int n = lv;
                    ui.Ipucu(r.cesit.ogeler[lv - 1], () => DarkStore.AssortNames[n] + (DarkStore.AssortDaily[n] > 0 ? $" · {Ft(DarkStore.AssortDaily[n])}" + Dil.L("/gün") : "") +
                             "\n" + Dil.L("Çeşit arttıkça daha çok sipariş gelir ama raf ve soğutma gideri artar."));
                }
                r.al = K.Al(r.kok, () => { DarkStore.I.Restock(a, 1f, true); Hemen(); });
                r.al.kok.AddToClassList("ki-doldur");
                ui.Ipucu(r.al.kok, Dil.L("Reyonu doldur"));
                return r;
            }

            void MarketYaz(DarkStore ds)
            {
                U.Metin(yer, $"{CityMap.DistrictNames[CityMap.RegionOf(ds.shop.tile)]} · {DarkStore.SizeNames[ds.size]}");
                long serbest = EconomyManager.I.FreeCash, hepsi = 0;
                int enAz = 0;
                for (int a = 1; a < reyonlar.Count; a++) if (ds.Fill01(a) < ds.Fill01(enAz)) enAz = a;
                for (int a = 0; a < reyonlar.Count; a++)
                {
                    var r = reyonlar[a];
                    float dolu = ds.Fill01(a);
                    long eksik = Math.Max(0L, ds.AisleCapacity(a) - ds.stock[a]);
                    hepsi += eksik;
                    r.cubuk.Ayarla(dolu, dolu < 0.25f ? K.Kirmizi : dolu < 0.5f ? K.Sari : K.Yesil);
                    U.Metin(r.miktar, $"{Ft(ds.stock[a])} / {Ft(ds.AisleCapacity(a))}");
                    U.Metin(r.yuzde, $"%{dolu * 100f:0}");
                    r.cesit.Yenile();
                    r.kok.EnableInClassList("secili", a == enAz && dolu < 0.5f);
                    // Para bütününe yetmese de alınabildiği kadar doldurulur (DarkStore.Restock)
                    if (eksik > 1000) r.al.Ayarla(Ft(eksik / 100 * 100), serbest > 0 ? K.AlDurum.Alinir : K.AlDurum.Pahali, 0f);
                    else r.al.Ayarla(Dil.L("dolu"), K.AlDurum.Tamam);
                }
                oto.Yenile();
                otoHedef.Yenile();
                U.Goster(otoHedef.kok, ds.autoRestock);

                bas.Ayarla("koli", Dil.L("Kendi marketin"), Dil.L("komisyon yok"));
                K.Ton(bas.alt, "k-iyi");
                soruMetni = Dil.F("Kendi deponu aç, market siparişlerini komisyonsuz sat. Ürünleri sen alırsın; brüt marj ~%{0:0}.", DarkStore.Margin * 100f) + "\n" +
                            Dil.L("Stok alış fiyatıyla tutulur. Stokta olmayan ürünler siparişten çıkar; sepetin çoğu yoksa sipariş kaçar. ") +
                            Dil.L("Boş raflı markete müşteri az gelir. Taze ürün her gün ~%12 bozulur. Çeşit arttıkça daha çok sipariş gelir ama raf ve soğutma gideri artar. ") +
                            Dil.L("Depo büyüdükçe kira ve toplayıcı sayısı artar, stok kapasitesi ve talep de artar.");
                U.Metin(s1.ad, Dil.L("bugün sipariş"));
                s1.Ayarla(ds.ordersToday.ToString());
                U.Metin(s2.ad, Dil.L("bugün brüt kâr"));
                s2.Ayarla(KB.Isaretli(ds.profitToday), KB.ParaTonu(ds.profitToday));
                BilgiYaz(0, "para", Dil.L("Satış"), Ft(ds.salesToday), null,
                         Dil.F("Toplam {0} sipariş · satış {1} · brüt kâr {2} · bozulan {3}", ds.ordersTotal, Ft(ds.salesTotal), Ft(ds.profitTotal), Ft(ds.spoiledTotal)));
                BilgiYaz(1, "fis", Dil.L("Günlük gider"), Ft(ds.DailyCost), null, Dil.L("Brüt kâr = satış − ürünün alış fiyatı. Kira, toplayıcı ve raf gideri her gece ayrıca kesilir."));
                BilgiYaz(2, "uyari", Dil.L("Stokta yoktu"), ds.lostToday > 0 ? Dil.F("{0} sipariş", ds.lostToday) : null, "k-kotu");
                BilgiYaz(3, "kart", Dil.F("{0}. gün", GameClock.I.Day - ds.openedDay + 1), Dil.F("{0} toplayıcı", DarkStore.SizePickers[ds.size]));
                U.Goster(kilit, false);

                U.Goster(al.kok, true);
                al.parlak = ds.TotalStock < ds.Capacity / 2;
                if (hepsi > 1000) al.Ayarla(Dil.F("Hepsini doldur · {0}", Ft(hepsi / 100 * 100)), serbest > 0 ? K.AlDurum.Alinir : K.AlDurum.Pahali, 0f);
                else al.Ayarla(Dil.L("Raflar dolu"), K.AlDurum.Tamam);
                alTik = () => { ds.RestockAll(1f, true); Hemen(); };

                U.Goster(al2.kok, ds.size < 3);
                if (ds.size >= 3) return;
                int yeni = ds.size + 1;
                al2.Ayarla(DarkStore.SizeCost[yeni], serbest, null, DarkStore.SizeNames[yeni]);
                al2Tik = () => ui.AskConfirm(Dil.L("Depo büyütülsün mü?"),
                    Dil.F("{0}: stok kapasitesi {1}, {2} toplayıcı, ", DarkStore.SizeNames[yeni], Ft(DarkStore.SizeCapacity[yeni]), DarkStore.SizePickers[yeni]) +
                    Dil.F("kira {0}/gün. Daha çok sipariş gelir.", Ft(DarkStore.SizeRent[yeni])), Dil.L("Büyüt"), () => { ds.Upgrade(); Hemen(); });
            }

            void MarketKapali(DarkStore ds)
            {
                U.Metin(yer, "");
                K.SimgeAyarla(kapali.simge, "koli");
                U.Metin(kapali.yazi, Dil.L("Depo merkeze yakın, açık bir bölgede kurulur. Kuryeler siparişi depodan alır, hazırlık ~6 dk."));
                long gider = DarkStore.SizeRent[1] + DarkStore.SizePickers[1] * DarkStore.PickerDaily + 5 * DarkStore.AssortDaily[2];
                bas.Ayarla("koli", Dil.L("Kendi marketin"), DarkStore.SizeNames[1]);
                K.Ton(bas.alt, "k-soluk");
                soruMetni = Dil.F("Kendi deponu aç, market siparişlerini komisyonsuz sat. Ürünleri sen alırsın; brüt marj ~%{0:0}.", DarkStore.Margin * 100f);
                U.Metin(s1.ad, Dil.L("günlük gider"));
                s1.Ayarla("~" + Ft(gider));
                U.Metin(s2.ad, Dil.L("brüt marj"));
                s2.Ayarla($"%{DarkStore.Margin * 100f:0}", "k-iyi");
                BilgiYaz(0, "koli", Dil.L("İlk stok"), "~" + Ft(DarkStore.SizeCapacity[1] * 8 / 10), null, Dil.L("ayrıca gerekir"));
                BilgiYaz(1, "kart", Dil.L("Toplayıcı"), DarkStore.SizePickers[1].ToString());
                BilgiYaz(2, "tik", Dil.L("Komisyon"), Dil.L("yok"), "k-iyi");
                BilgiYaz(3, null, null, null);
                string engel = ds.LockReason;
                U.Goster(kilit, engel.Length > 0);
                U.Metin(kilit, engel);
                U.Goster(al.kok, true);
                al.parlak = true;
                al.Ayarla(DarkStore.SizeCost[1], EconomyManager.I.FreeCash, engel.Length > 0 ? Dil.L("Henüz kilitli") : null, Dil.L("Marketi aç"));
                alTik = () =>
                {
                    if (ds.LockReason.Length > 0) return;
                    ui.AskConfirm(Dil.F("{0} açılsın mı?", DarkStore.StoreName),
                        Dil.F("{0} açılış bedeli serbest kasadan ödenir. Her gün kira, toplayıcı ve raf gideri çıkar. ", Ft(DarkStore.SizeCost[1])) +
                        Dil.L("Açtıktan sonra raflar boş: stok almayı unutma (otomatik stok varsayılan açık)."), Dil.L("Aç"), () => { ds.Open(); Hemen(); });
                };
                U.Goster(al2.kok, false);
            }

            // ================================================================== mutfak

            MarkaSatiri MarkaKur()
            {
                var r = new MarkaSatiri();
                r.s = K.Satir(markaKap);
                r.s.kok.AddToClassList("ki-marka");
                r.simge = K.Simge(r.s.sol, "dukkan", 38f);
                r.cubuk = K.Cubuk(r.s.orta, "ince", "ki-populer");
                ui.Ipucu(r.cubuk.kok, () => r.m == null ? null : Dil.F("Popülerlik {0:0.00}", r.m.populerlik));
                r.siparis = K.Yazi(r.s.orta, "", "dk-siparis");
                r.satis = K.Yazi(r.s.orta, "", "k-orta", "ki-satis");
                r.al = K.Al(r.s.sag, () => { SanalMutfak.I.MenuGelistir(r.m); Hemen(); });
                r.al.kok.AddToClassList("ki-menu");
                ui.Ipucu(r.al.kok, () => r.m == null ? null : r.m.menu < 3 ? Dil.F("Menüyü geliştir: {0}. seviye ({1})", r.m.menu + 1, Ft(SanalMutfak.I.MenuBedel(r.m))) : Dil.L("en üst"));
                return r;
            }

            void MarkaYaz(MarkaSatiri r, SanalMutfak.MarkaDurum m)
            {
                r.m = m;
                K.SimgeRenk(r.simge, m.T.renk);
                U.Metin(r.s.ad, m.T.ad);
                U.Metin(r.s.alt, Dil.F("{0} · menü {1}/3", m.T.tur, m.menu));
                r.cubuk.Ayarla(m.populerlik / SanalMutfak.EnFazlaPopulerlik, m.populerlik >= 1f ? K.Yesil : m.populerlik >= 0.6f ? K.Sari : K.Turuncu);
                U.Metin(r.siparis, Dil.F("{0} sipariş", m.bugunSiparis));
                U.Metin(r.satis, Ft(m.bugunSatis));
                r.al.Ayarla(SanalMutfak.I.MenuBedel(m), EconomyManager.I.FreeCash, null, Dil.L("Menü"), m.menu >= 3);
            }

            string MutfakAciklamasi() =>
                Dil.L("Sadece uygulamada satılan kendi yemek markaların, tek bir mutfakta. Komisyon yok, sepetin tamamı senin.") + "\n" +
                Dil.F("Malzeme sepetin %{0:0}'si, her teslimatta gider yazılır. Mutfağın kira ve enerjisi günde {1}, ", SanalMutfak.GidaOrani * 100f, Ft(SanalMutfak.GunlukKira)) +
                Dil.F("her marka için bir aşçı günde {0}. Yeni marka 0,6 popülerlikle başlar; her gün biraz artar, iyi puan yükseltir, ", Ft(SanalMutfak.AsciGunluk)) +
                Dil.L("kötü puan düşürür. Menü geliştirme talebi ve müşteri puanını artırır. Siparişler normal yemek siparişi gibi kuryelere gider.");

            void MutfakYaz(SanalMutfak sm)
            {
                U.Metin(yer, $"{CityMap.DistrictOf(sm.Acik[0].shop.tile)} · 10:00–23:00");
                markalar.Esitle(sm.Acik);
                bas.Ayarla("dukkan", Dil.L("Sanal mutfak"), Dil.L("komisyon yok"));
                K.Ton(bas.alt, "k-iyi");
                soruMetni = MutfakAciklamasi();
                long dun = sm.dunSatis - sm.dunMalzeme - sm.dunGider;
                U.Metin(s1.ad, Dil.L("bugün sipariş"));
                s1.Ayarla(sm.bugunSiparis.ToString());
                U.Metin(s2.ad, Dil.L("dün net"));
                s2.Ayarla(KB.Isaretli(dun), KB.ParaTonu(dun));
                BilgiYaz(0, "para", Dil.L("Bugünkü satış"), Ft(sm.bugunSatis), null, Dil.F("satış {0} − malzeme {1} − gider {2}", Ft(sm.dunSatis), Ft(sm.dunMalzeme), Ft(sm.dunGider)));
                BilgiYaz(1, "fis", Dil.L("Günlük gider"), Ft(sm.GunlukGider), null, Dil.F("{0} aşçı", sm.Acik.Count));
                BilgiYaz(2, "grafik", Dil.L("Toplam kalan"), KB.Isaretli(sm.toplamSatis - sm.toplamMalzeme - sm.toplamGider), null, Dil.F("{0} sipariş", sm.toplamSiparis));
                BilgiYaz(3, "takvim", Dil.L("Açıldığından beri"), Dil.F("{0} gün", GameClock.I.Day - sm.acilisGunu + 1));
                U.Goster(kilit, false);
                U.Goster(al2.kok, false);
                int sira = sm.SiradakiMarka;
                U.Goster(al.kok, sira >= 0);
                if (sira < 0) return;
                var t = SanalMutfak.Markalar[sira];
                al.parlak = true;
                al.Ayarla(SanalMutfak.MarkaBedeli, EconomyManager.I.FreeCash, null, t.ad);
                alTik = () => ui.AskConfirm(Dil.L("Yeni sanal marka"),
                    Dil.F("{0} aynı mutfakta açılır: sepet {1}–{2}, bir aşçı daha (günde {3}).", t.ad, Ft(t.sepetMin), Ft(t.sepetMax), Ft(SanalMutfak.AsciGunluk)),
                    Dil.L("Evet, aç"), () => { sm.MarkaAc(); Hemen(); });
            }

            void MutfakKapali(SanalMutfak sm)
            {
                U.Metin(yer, "");
                K.SimgeAyarla(kapali.simge, "dukkan");
                var sb = new System.Text.StringBuilder(Dil.L("Sadece uygulamada satılan kendi yemek markaların, tek bir mutfakta. Komisyon yok, sepetin tamamı senin.")).Append("\n");
                foreach (var t in SanalMutfak.Markalar) sb.Append("\n").Append(t.ad).Append(" · ").Append(Dil.F("{0} · sepet {1}–{2}", t.tur, Ft(t.sepetMin), Ft(t.sepetMax)));
                U.Metin(kapali.yazi, sb.ToString());
                bas.Ayarla("dukkan", Dil.L("Sanal mutfak"), Dil.L("komisyon yok"));
                K.Ton(bas.alt, "k-iyi");
                soruMetni = MutfakAciklamasi();
                U.Metin(s1.ad, Dil.L("günlük gider"));
                s1.Ayarla(Ft(SanalMutfak.GunlukKira + SanalMutfak.AsciGunluk));
                U.Metin(s2.ad, Dil.L("marka"));
                s2.Ayarla(SanalMutfak.Markalar.Length.ToString());
                BilgiYaz(0, "dukkan", Dil.L("İlk marka"), SanalMutfak.Markalar[0].ad);
                BilgiYaz(1, "para", Dil.L("Yeni marka"), Ft(SanalMutfak.MarkaBedeli));
                BilgiYaz(2, null, null, null);
                BilgiYaz(3, null, null, null);
                string engel = sm.KilitNedeni;
                U.Goster(kilit, engel.Length > 0);
                U.Metin(kilit, engel);
                U.Goster(al2.kok, false);
                U.Goster(al.kok, true);
                al.parlak = true;
                al.Ayarla(SanalMutfak.KurulumBedeli, EconomyManager.I.FreeCash, engel.Length > 0 ? Dil.L("Henüz kilitli") : null, Dil.L("Mutfağı kur"));
                alTik = () => ui.AskConfirm(Dil.L("Sanal mutfak kur"),
                    Dil.F("Şehirde bir mutfak kiralanır, ekipman alınır ve ilk markan {0} uygulamada açılır. ", SanalMutfak.Markalar[0].ad) +
                    Dil.F("Bedel {0}, günlük gider {1}.", Ft(SanalMutfak.KurulumBedeli), Ft(SanalMutfak.GunlukKira + SanalMutfak.AsciGunluk)),
                    Dil.L("Evet, kur"), () => { sm.Kur(); Hemen(); });
            }
        }
    }
}
