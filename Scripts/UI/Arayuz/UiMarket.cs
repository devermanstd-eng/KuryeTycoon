using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>
    /// Kendi Marketin penceresi (UI Toolkit, Yazıcı ile; eski IMGUI DrawMarket yerine).
    /// Kapalıyken açılış kartı (bedel, günlük gider, ilk stok). Açıkken bugünün sayıları kutularda, depo bilgisi ve işlemler;
    /// her reyon tek kart: doluluk çubuğu, çeşit seçimi, doldur. Otomatik stok ve hedef doluluk en altta.
    /// </summary>
    public partial class GameUI
    {
        class UiMarket : UiSekme
        {
            Yazici y;
            readonly string[] cesitAdlari = new string[3];

            protected override void Kur() { y = new Yazici(ui, kok); }

            public override void Yenile()
            {
                var ds = DarkStore.I;
                if (ds == null || GameClock.I == null) return;
                y.Basla();
                // u281: giriş başlığın ? rozetinde; bilgi satırları hap; otomatik stok ayar satırı
                y.Bolum(DarkStore.StoreName, Dil.F("Kendi deponu aç, market siparişlerini komisyonsuz sat. Ürünleri sen alırsın; brüt marj ~%{0:0}.", DarkStore.Margin * 100f) + "\n\n" +
                         Dil.L("Stok alış fiyatıyla tutulur. Stokta olmayan ürünler siparişten çıkar; sepetin çoğu yoksa sipariş kaçar. ") +
                         Dil.L("Boş raflı markete müşteri az gelir. Taze ürün her gün ~%12 bozulur. Çeşit arttıkça daha çok sipariş gelir ama raf ve soğutma gideri artar. ") +
                         Dil.L("Depo büyüdükçe kira ve toplayıcı sayısı artar, stok kapasitesi ve talep de artar."));

                if (!ds.IsOpen) { Kapali(ds); y.Bitir(); return; }

                // Bugün
                y.KutularBasla();
                y.Kutu(Dil.L("Bugün sipariş"), ds.ordersToday.ToString(), ds.lostToday > 0 ? Dil.F("stoktan kaçan {0}", ds.lostToday) : null, null, null,
                       ds.lostToday > 0 ? U.Uyari : (Color?)null);
                y.Kutu(Dil.L("Satış"), Ft(ds.salesToday), Dil.L("bugün"));
                y.Kutu(Dil.L("Brüt kâr"), Ft(ds.profitToday), Dil.F("gider {0}/gün", Ft(ds.DailyCost)), MoneyColor(ds.profitToday - ds.DailyCost),
                       Dil.L("Brüt kâr = satış − ürünün alış fiyatı. Kira, toplayıcı ve raf gideri her gece ayrıca kesilir."));
                y.Kutu(Dil.L("Stok"), $"%{ds.TotalStock * 100f / Mathf.Max(1L, ds.Capacity):0}", $"{Ft(ds.TotalStock)} / {Ft(ds.Capacity)}", null,
                       Dil.L("Stok alış fiyatıyla tutulur. Taze ürün her gece ~%12 bozulur: fazla stok tutma."));
                y.KutularBitir();
                y.HapSatirBasla();
                y.Hap(DarkStore.SizeNames[ds.size]);
                y.Hap(CityMap.DistrictNames[CityMap.RegionOf(ds.shop.tile)]);
                y.Hap(Dil.F("{0}. gün · {1} toplayıcı", GameClock.I.Day - ds.openedDay + 1, DarkStore.SizePickers[ds.size]));
                y.Hap(Dil.F("toplam {0} sipariş", ds.ordersTotal), null,
                      Dil.F("Toplam {0} sipariş · satış {1} · brüt kâr {2} · bozulan {3}", ds.ordersTotal, Ft(ds.salesTotal), Ft(ds.profitTotal), Ft(ds.spoiledTotal)));
                y.HapSatirBitir();
                y.SatirBasla();
                var tile = ds.shop.tile;
                y.Dugme(Dil.L("Haritada göster"), () => { if (MapCamera.I != null) MapCamera.I.FocusOn(tile, 0.75f); }, true, "kucuk-dg");
                if (ds.size < 3)
                {
                    int yeni = ds.size + 1;
                    long bedel = DarkStore.SizeCost[yeni];
                    y.Dugme(Dil.F("Büyüt: {0} — {1}", DarkStore.SizeNames[yeni], Ft(bedel)), () => ui.AskConfirm(Dil.L("Depo büyütülsün mü?"),
                        Dil.F("{0}: stok kapasitesi {1}, {2} toplayıcı, ", DarkStore.SizeNames[yeni], Ft(DarkStore.SizeCapacity[yeni]), DarkStore.SizePickers[yeni]) +
                        Dil.F("kira {0}/gün. Daha çok sipariş gelir.", Ft(DarkStore.SizeRent[yeni])), Dil.L("Büyüt"), () => ds.Upgrade()), true, "kucuk-dg");
                }
                y.SatirBitir();

                // Reyonlar
                y.Bolum(Dil.L("Reyonlar"), Dil.L("Çeşit arttıkça daha çok sipariş gelir ama raf ve soğutma gideri artar."));
                for (int lv = 1; lv <= 3; lv++)
                    cesitAdlari[lv - 1] = DarkStore.AssortNames[lv] + (DarkStore.AssortDaily[lv] > 0 ? $" +{Ft(DarkStore.AssortDaily[lv])}" : "");
                long hepsi = 0;
                for (int a = 0; a < DarkStore.Aisles; a++)
                {
                    int reyon = a;
                    float dolu = ds.Fill01(a);
                    long eksik = System.Math.Max(0, ds.AisleCapacity(a) - ds.stock[a]);
                    hepsi += eksik;
                    y.KartBasla();
                    y.Cubuk(DarkStore.AisleNames[a], dolu, dolu < 0.25f ? U.Kotu : dolu < 0.5f ? U.Uyari : U.Iyi,
                            $"{Ft(ds.stock[a])} / {Ft(ds.AisleCapacity(a))}");
                    y.Secim(cesitAdlari, ds.assortment[a] - 1, v => ds.SetAssortment(reyon, v + 1));
                    y.SatirBasla();
                    y.Dugme(Dil.F("Doldur ({0})", Ft(eksik / 100 * 100)), () => ds.Restock(reyon, 1f, true), eksik > 1000, "kucuk-dg");
                    y.SatirBitir();
                    y.KartBitir();
                }
                y.Dugme(Dil.F("Bütün reyonları doldur ({0})", Ft(hepsi / 100 * 100)), () => ds.RestockAll(1f, true), hepsi > 1000, "vurgu");

                y.Bolum(Dil.L("Otomatik stok"));
                y.AyarOnay(Dil.L("Otomatik stok"), Dil.F("her sabah %{0:0}'e tamamla, serbest kasadan", ds.restockTarget * 100f), ds.autoRestock, v => ds.autoRestock = v);
                if (ds.autoRestock)
                    y.Kaydirici(Dil.L("Hedef doluluk"), ds.restockTarget, 0.4f, 1f, $"%{ds.restockTarget * 100f:0}", v => ds.restockTarget = Mathf.Round(v * 20f) / 20f);
                y.Bitir();
            }

            void Kapali(DarkStore ds)
            {
                long gider = DarkStore.SizeRent[1] + DarkStore.SizePickers[1] * DarkStore.PickerDaily + 5 * DarkStore.AssortDaily[2];
                y.KartBasla();
                y.Baslik($"{DarkStore.StoreName} — {DarkStore.SizeNames[1]}");
                y.KutularBasla();
                y.Kutu(Dil.L("Açılış"), Ft(DarkStore.SizeCost[1]), Dil.L("raf, soğutucu, tadilat"));
                y.Kutu(Dil.L("Günlük gider"), $"~{Ft(gider)}", Dil.F("kira, {0} toplayıcı, raflar", DarkStore.SizePickers[1]));
                y.Kutu(Dil.L("İlk stok"), $"~{Ft(DarkStore.SizeCapacity[1] * 8 / 10)}", Dil.L("ayrıca gerekir"));
                y.KutularBitir();
                y.Kucuk(Dil.L("Depo merkeze yakın, açık bir bölgede kurulur. Kuryeler siparişi depodan alır, hazırlık ~6 dk."));
                string kilit = ds.LockReason;
                if (kilit != "") y.Uyari(kilit);
                y.Dugme(Dil.F("Marketi aç — {0}", Ft(DarkStore.SizeCost[1])), () => ui.AskConfirm(Dil.F("{0} açılsın mı?", DarkStore.StoreName),
                    Dil.F("{0} açılış bedeli serbest kasadan ödenir. Her gün kira, toplayıcı ve raf gideri çıkar. ", Ft(DarkStore.SizeCost[1])) +
                    Dil.L("Açtıktan sonra raflar boş: stok almayı unutma (otomatik stok varsayılan açık)."), Dil.L("Aç"), () => ds.Open()), kilit == "", "vurgu");
                y.KartBitir();
            }
        }
    }
}
