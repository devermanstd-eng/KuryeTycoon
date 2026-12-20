using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>
    /// Yeni sekmeler (UI Toolkit, Yazici ile):
    ///  • İşletme > Bölgeler: bölge müdürleri, adaylar ve atama (BolgeMudurleri).
    ///  • Ekip > Efsaneler: rütbeler, efsane kuryeler ve koleksiyon (KuryeKariyer).
    /// Hepsi yarım saniyede bir yenilenir.
    /// </summary>
    public partial class GameUI
    {
        abstract class UiYaziciSekme : UiSekme
        {
            protected Yazici y;
            float son = -10f;
            protected override void Kur() { y = new Yazici(ui, kok); }
            public override void Acildi() { son = -10f; }
            public override void Yenile()
            {
                if (GameClock.I == null || (!Yazici.HemenYenile && Time.unscaledTime - son < 0.5f)) return;
                son = Time.unscaledTime;
                y.Basla();
                Yaz();
                y.Bitir();
            }
            protected abstract void Yaz();
        }

        // ================================================================== Bölge müdürleri

        class UiBolgeler : UiYaziciSekme
        {
            protected override void Yaz()
            {
                var bm = BolgeMudurleri.I;
                var map = CityMap.I;
                if (bm == null || map == null) return;
                // u281: giriş başlığın ? rozetinde; bölge kartında müdür tek satır + haplar, ayarları katlanır; adaylar kart
                y.Bolum(Dil.L("Bölge müdürleri"),
                        Dil.L("Her bölgeye bir müdür ata: bölgedeki dükkanları senin yerine yönetsin.") + "\n\n" +
                        Dil.L("Müdür bölgesindeki dükkanların siparişini artırır, memnuniyetlerini her gün yükseltir, sözleşme yenilemede rakip teklif ") +
                        Dil.L("gelince kart açmadan karar verir (mevcut şartlarla tutar ya da teklife eşitler) ve istersen yeni dükkanlarla anlaşır ") +
                        Dil.L("(kasada bedelin 3 katı varsa). Görevde kaldıkça deneyim kazanır (5 seviye). Maaşı her gün ödenir; atarken bir aylık maaş işe alım bedeli. ") +
                        Dil.L("Ayrıca bölgedeki dükkanların komisyon kartlarında senin yerine karar verir, istersen her sabah dükkan ortaklık seviyelerine yatırım yapar ") +
                        Dil.L("ve iki günde bir 2 saatlik sipariş hücumu başlatabilir. Kurye kaynaklı iade kartlarını da o karara bağlar. İki ve daha çok müdür varken gün sonu raporu kart olarak açılmaz."));
                if (!BolgeMudurleri.Acik) { y.Uyari(Dil.L("İkinci bölge açılınca müdür atayabilirsin (Gelişim > yeni bölge).")); return; }

                y.KutularBasla();
                y.Kutu(Dil.L("Müdürler"), $"{bm.Mudurler.Count} / {map.UnlockLevel}", Dil.L("açık bölge başına bir"), UITheme.AccentCizgi);
                y.Kutu(Dil.L("Günlük maaş"), Ft(bm.GunlukToplamMaas), Dil.F("toplam ödenen {0}", Ft(bm.odenen)));
                int yen = 0, imz = 0;
                foreach (var m in bm.Mudurler) { yen += m.yenilenen; imz += m.imzalanan; }
                y.Kutu(Dil.L("İşleri"), $"{imz} / {yen}", Dil.L("yeni · yenileme"));   // u323: "0 yeni · 0 yenileme" dar kutuda kesiliyordu ("0 yeni · 0 y…")
                y.Kutu(Dil.L("Kurye hesapları"), $"{CourierManager.I.Couriers.Count}/{UpgradeManager.I.CourierCap}",
                       FiloMerkezi.Toplam > 0 ? Dil.F("filo merkezlerinden +{0}", FiloMerkezi.EkHesap) : FiloMerkezi.Acik ? Dil.L("filo merkezi kurulabilir") : Dil.L("100 hesaptan sonra filo merkezi"),
                       null, FiloMerkezi.Aciklama);
                y.KutularBitir();

                for (int b = 1; b <= map.UnlockLevel; b++)
                {
                    var m = bm.MuduruOf(b);
                    y.KartBasla();
                    y.Tablo(new[] { $"<b>{CityMap.DistrictNames[b]}</b>", Dil.F("{0} sözleşmeli · {1} boş", bm.DukkanSayisi(b, true), bm.DukkanSayisi(b, false)) });
                    if (m != null)
                    {
                        var mm = m;
                        int lv = BolgeMudurleri.Seviye(m);
                        int kalan = BolgeMudurleri.SonrakiSeviyeyeGun(m);
                        y.Yazi(Dil.F("{0} · {1} · yetenek %{2:0}", m.ad, BolgeMudurleri.UzmanlikAdlari[m.uzmanlik], m.yetenek * 100f), "kucuk");
                        y.HapSatirBasla();
                        y.Hap(Dil.F("{0}. seviye", lv), null, Dil.F("{0}. seviye · {1} gün", lv, m.gun) + (kalan > 0 ? Dil.F(" (sonraki seviyeye {0} gün)", kalan) : Dil.L(" (en üst)")));
                        y.Hap(Dil.F("sipariş +%{0:0.#}", BolgeMudurleri.TalepEki(m) * 100f), "iyi");
                        y.Hap(Dil.F("memnuniyet +{0:0.#}/gün", BolgeMudurleri.MemnuniyetArtisi(m)), "iyi");
                        y.Hap(Dil.F("{0}/ay", Ft(BolgeMudurleri.AylikMaas(m))), null, Dil.F("{0}/ay ({1}/gün)", Ft(BolgeMudurleri.AylikMaas(m)), Ft(BolgeMudurleri.GunlukMaas(m))));
                        y.Hap(Dil.F("{0} iş", m.imzalanan + m.yenilenen + m.kartKarari), null,
                              Dil.F("{0} yeni sözleşme · {1} yenileme · {2} karar · {3} dükkan seviyesi ({4})", m.imzalanan, m.yenilenen, m.kartKarari, m.yatirimSayisi, Ft(m.yatirimToplam)));
                        y.HapSatirBitir();
                        if (BolgeMudurleri.HucumAktif(m))
                            y.Not(Dil.F("Sipariş hücumu sürüyor: bölgede siparişler ×{0:0.#}.", BolgeMudurleri.HucumCarpanDegeri));
                        else
                        {
                            y.SatirBasla();
                            y.Dugme(BolgeMudurleri.HucumHazir(m) ? Dil.F("Sipariş hücumu başlat (2 saat, sipariş ×{0:0.#})", BolgeMudurleri.HucumCarpanDegeri)
                                                                 : Dil.F("Sipariş hücumu ({0} hazır)", GameClock.I.DateOf(m.hucumHazirGun)),
                                    () => bm.HucumBaslat(mm), BolgeMudurleri.HucumHazir(m), "kucuk-dg");
                            y.SatirBitir();
                        }
                        string sag = m.otoYatirim ? Dil.F("yatırım %{0}", m.yatirimYuzde) : null;
                        if (y.KatlanirBasla("bolge-mudur-" + b, Dil.L("Müdür ayarları"), sag))
                        {
                            y.AyarOnay(Dil.L("Yeni dükkanlarla kendisi anlaşsın"), Dil.L("kasada bedelin 3 katı varsa"), m.otoSozlesme, val => mm.otoSozlesme = val);
                            y.AyarOnay(Dil.L("Dükkan seviyelerine kendisi yatırsın"), Dil.L("her sabah, serbest kasadan"), m.otoYatirim, val => mm.otoYatirim = val);
                            if (m.otoYatirim)
                                y.Kaydirici(Dil.L("Günlük yatırım payı"), m.yatirimYuzde, 5f, 60f, Dil.F("serbest kasanın %{0}'i", m.yatirimYuzde),
                                            val => mm.yatirimYuzde = Mathf.RoundToInt(val / 5f) * 5);
                            y.SatirBasla();
                            y.Dugme(Dil.L("Görevden al"), () => ui.AskConfirm(Dil.L("Görevden al"), Dil.F("{0} bölge müdürlüğünden ayrılacak. İşe alım bedeli geri gelmez.", mm.ad),
                                Dil.L("Evet, görevden al"), () => bm.GorevdenAl(mm)), true, "kucuk-dg tehlike");
                            y.SatirBitir();
                        }
                        y.KatlanirBitir();
                    }
                    else
                    {
                        y.Kucuk(Dil.L("Müdür yok: sözleşme yenilemeleri sana kart olarak gelir."));
                        int bb = b;
                        if (bm.Adaylar.Count > 0)
                        {
                            y.SatirBasla();
                            foreach (var a in bm.Adaylar)
                            {
                                var aa = a;
                                long bedel = BolgeMudurleri.IseAlimBedeli(a);
                                y.Dugme(Dil.F("{0} ata — {1}", a.ad, Ft(bedel)), () => bm.Ata(aa, bb), EconomyManager.I.FreeCash >= bedel, "kucuk-dg");
                            }
                            y.SatirBitir();
                        }
                    }
                    FiloSatiri(b);
                    y.KartBitir();
                }

                // Adaylar: uzmanlık açıklamaları başlığın ? rozetinde; her aday tek kart
                var uz = new System.Text.StringBuilder();
                for (int u = 0; u < BolgeMudurleri.UzmanlikAdlari.Length; u++)
                    uz.Append(u > 0 ? "\n" : "").Append(Dil.F("{0} uzmanı: {1}", BolgeMudurleri.UzmanlikAdlari[u], BolgeMudurleri.UzmanlikAciklamalari[u]));
                y.Bolum(Dil.F("Adaylar ({0})", bm.Adaylar.Count), uz.ToString());
                if (bm.Adaylar.Count == 0) y.Yazi(Dil.L("Aday yok. Ara: 3 aday gelir (ücretsiz)."), "bos-durum");
                foreach (var a in bm.Adaylar)
                {
                    y.KartBasla();
                    y.Tablo(new[] { $"<b>{a.ad}</b>", Dil.F("{0}/ay", Ft(BolgeMudurleri.AylikMaas(a))) });
                    y.HapSatirBasla();
                    y.Hap(BolgeMudurleri.UzmanlikAdlari[a.uzmanlik], null, BolgeMudurleri.UzmanlikAciklamalari[a.uzmanlik]);
                    y.Hap(Dil.F("yetenek %{0:0}", a.yetenek * 100f));
                    if (a.gun > 0) y.Hap(Dil.L("tecrübeli"), "iyi");
                    y.Hap(Dil.F("işe alım {0}", Ft(BolgeMudurleri.IseAlimBedeli(a))));
                    y.HapSatirBitir();
                    y.KartBitir();
                }
                y.SatirBasla();
                y.Dugme(bm.AdayYenilenebilir ? Dil.L("Aday ara") : Dil.L("Aday ara (3 günde bir)"), () => bm.AdaylariYenile(), bm.AdayYenilenebilir, "kucuk-dg");
                y.SatirBitir();
            }

            /// <summary>Bölgenin filo merkezi (u68): seviye hapı (ayrıntı ipucunda) ve kurma / büyütme düğmesi; kilitliyse gizli (kutunun ipucunda).</summary>
            void FiloSatiri(int bolge)
            {
                int lv = FiloMerkezi.Seviye(bolge);
                string kilit = FiloMerkezi.Kilit(bolge);
                long bedel = FiloMerkezi.Bedel;
                if (lv == 0 && kilit.Length > 0) return;
                y.SatirBasla();
                if (lv > 0)
                {
                    y.Kucuk(Dil.F("Filo merkezi {0}. seviye", lv));
                    y.Yardim(Dil.F("{0}. seviye · +{1} kurye hesabı · kira {2}/gün", lv, lv * FiloMerkezi.HesapPerSeviye, Ft(lv * FiloMerkezi.SeviyeGunlukGider)));
                }
                if (kilit.Length == 0)
                {
                    int bb = bolge;
                    y.Dugme(lv > 0 ? Dil.F("Filo merkezini büyüt (+{0} hesap) — {1}", FiloMerkezi.HesapPerSeviye, Ft(bedel)) : Dil.F("Filo merkezi kur (+{0} hesap) — {1}", FiloMerkezi.HesapPerSeviye, Ft(bedel)),
                            () => FiloMerkezi.Kur(bb), EconomyManager.I.FreeCash >= bedel, "kucuk-dg");
                }
                y.SatirBitir();
            }
        }

        // ================================================================== Efsaneler ve rütbeler

        class UiEfsaneler : UiYaziciSekme
        {
            static readonly string[] TabloBaslik = new string[4];
            static readonly string[] RutbeHucre = new string[3];
            static readonly string[] KuryeHucre = new string[4];

            protected override void Yaz()
            {
                var cm = CourierManager.I;
                if (cm == null) return;
                // u279: giriş paragrafı başlığın ? rozetinde; rütbeler ve en tecrübeliler tablo; bilinmeyen efsaneler tek satır hap
                y.Bolum(Dil.L("Kariyer ve efsaneler"),
                        Dil.L("Kuryeler teslimat yaptıkça seviye atlar ve rütbe kazanır. Çok nadiren lakaplı bir efsane kurye başvurur.") + "\n\n" +
                        Dil.L("Seviye hızı artırır (seviye başı +%4); rütbeler küçük ayrıcalıklar ekler. Efsaneler başvuruların yaklaşık %1'i (şirketin 5. gününden sonra), ") +
                        Dil.L("kayıt sürecinde neredeyse hiç vazgeçmez. İşe aldığın efsaneler bu bilgisayardaki koleksiyona yazılır."));

                var sayac = new int[KuryeKariyer.Rutbeler.Length];
                int efsane = 0;
                foreach (var c in cm.Couriers) { sayac[KuryeKariyer.Rutbe(c.level)]++; if (KuryeKariyer.EfsaneMi(c)) efsane++; }
                y.KutularBasla();
                y.Kutu(Dil.L("Efsaneler ekipte"), efsane.ToString(), Dil.F("koleksiyon {0}/{1}", KuryeKariyer.KoleksiyonSayisi, KuryeKariyer.EfsaneSayisi), MapFx.Altin);
                y.Kutu(Dil.L("Usta ve üstü"), (sayac[3] + sayac[4] + sayac[5] + sayac[6]).ToString(), Dil.F("{0} kuryeden", cm.Couriers.Count));
                y.Kutu(Dil.L("Seri"), Kutlama.I != null ? $"×{Kutlama.I.seri}" : "—", Kutlama.I != null ? Dil.F("rekor {0}", Kutlama.I.enIyiSeri) : "");
                y.KutularBitir();

                // En tecrübeliler: tablo (sonraki rütbe satırın ipucunda)
                y.Bolum(Dil.L("Ekipteki en tecrübeliler"));
                var liste = new System.Collections.Generic.List<Courier>(cm.Couriers);
                liste.Sort((a, b) => b.level != a.level ? b.level.CompareTo(a.level) : b.deliveries.CompareTo(a.deliveries));
                if (liste.Count == 0) y.Yazi(Dil.L("Henüz kurye yok."), "bos-durum");
                else
                {
                    y.KartBasla("kapsama-tablo");
                    TabloBaslik[0] = Dil.L("Kurye"); TabloBaslik[1] = Dil.L("Rütbe"); TabloBaslik[2] = Dil.L("Seviye"); TabloBaslik[3] = Dil.L("Teslimat");
                    y.Tablo(TabloBaslik, true);
                    for (int i = 0; i < liste.Count && i < 8; i++)
                    {
                        var c = liste[i];
                        int sonraki = KuryeKariyer.SonrakiRutbeSeviyesi(c.level);
                        KuryeHucre[0] = c.ShortName;
                        KuryeHucre[1] = KuryeKariyer.RutbeAdi(c.level);
                        KuryeHucre[2] = c.level.ToString();
                        KuryeHucre[3] = c.deliveries.ToString();
                        y.Tablo(KuryeHucre, false, KuryeKariyer.EfsaneMi(c) ? MapFx.Altin : (Color?)null, null,
                                c.courierName + (sonraki > 0 ? Dil.F(" · {0} için seviye {1}", KuryeKariyer.Rutbeler[KuryeKariyer.Rutbe(c.level) + 1], sonraki) : ""));
                    }
                    y.KartBitir();
                }

                // Rütbeler: tablo, seyrek bakılır: kapalı bölüm (ayrıcalık satırın ipucunda)
                if (y.KatlanirBasla("efsane-rutbe", Dil.L("Rütbeler")))
                {
                    RutbeHucre[0] = Dil.L("Rütbe"); RutbeHucre[1] = Dil.L("Seviye"); RutbeHucre[2] = Dil.L("Kurye");
                    y.Tablo(RutbeHucre, true);
                    for (int r = 0; r < KuryeKariyer.Rutbeler.Length; r++)
                    {
                        int minLv = 0;
                        for (int lv = 1; lv < 40; lv++) if (KuryeKariyer.Rutbe(lv) == r) { minLv = lv; break; }
                        string ayr = KuryeKariyer.RutbeAyricaliklari[r];
                        var satir = new[] { KuryeKariyer.Rutbeler[r], $"{minLv}+", sayac[r].ToString() };
                        y.Tablo(satir, false, null, null, ayr == "—" ? Dil.L("seviye hız bonusu") : ayr);
                    }
                    y.Kucuk(Dil.L("Ayrıcalıkları görmek için satırın üstüne gel."));
                }
                y.KatlanirBitir();

                // Koleksiyon: tanıştıkların kart, tanışmadıkların tek satır hap
                y.Bolum(Dil.F("Efsane koleksiyonu ({0}/{1})", KuryeKariyer.KoleksiyonSayisi, KuryeKariyer.EfsaneSayisi));
                for (int e = 0; e < KuryeKariyer.EfsaneSayisi; e++)
                {
                    if (!KuryeKariyer.Koleksiyonda(e)) continue;
                    y.KartBasla();
                    y.Baslik("★ " + KuryeKariyer.EfsaneLakaplari[e]);
                    y.Kucuk(KuryeKariyer.EfsaneAciklamalari[e]);
                    y.KartBitir();
                }
                if (KuryeKariyer.KoleksiyonSayisi < KuryeKariyer.EfsaneSayisi)
                {
                    y.HapSatirBasla();
                    for (int e = 0; e < KuryeKariyer.EfsaneSayisi; e++)
                        if (!KuryeKariyer.Koleksiyonda(e))
                            y.Hap("? " + KuryeKariyer.EfsaneLakaplari[e], null, Dil.L("Henüz tanışmadın. Başvurular arasında bir gün çıkabilir."));
                    y.HapSatirBitir();
                }
            }
        }
    }
}
