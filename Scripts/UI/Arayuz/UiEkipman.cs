using System.Collections.Generic;
using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>
    /// Ekipman penceresi (UI Toolkit, Yazıcı ile). u279: sade düzen: önce sayı kutuları (eksik, depo, çanta, depozito), tek satır
    /// mevsim uyarısı, her ekipman için kısa kart (ad + fiyat, tek satır fayda, sayı hapları, tek düğme); uzun açıklamalar ?
    /// rozetlerinde; kurye bazında görünüm kapalı bölümde.
    /// </summary>
    public partial class GameUI
    {
        class UiEkipman : UiSekme
        {
            Yazici y;
            readonly List<string> kuryeAdlari = new List<string>();
            readonly List<string> depo = new List<string>();

            protected override void Kur() { y = new Yazici(ui, kok); }

            /// <summary>u279: kartta görünen tek satırlık fayda; sayılarla tam açıklama (e.effect) ? rozetinde.</summary>
            static string KisaFayda(EquipmentKind k)
            {
                switch (k)
                {
                    case EquipmentKind.KisMontu: return Dil.L("Kışın hızlı, sağlıklı ve moralli");
                    case EquipmentKind.Yagmurluk: return Dil.L("Yağmurda hızlı, paket ıslanmaz");
                    case EquipmentKind.YazTisort: return Dil.L("Sıcakta hızlı, geç yorulur");
                    case EquipmentKind.TermalCanta: return Dil.L("Yemek sıcak kalır, daha az hasar");
                    case EquipmentKind.Kask: return Dil.L("Kaza riski çok daha az");
                    case EquipmentKind.Powerbank: return Dil.L("Telefon kapanmaz, geç yorulur");
                }
                return "";
            }

            public override void Yenile()
            {
                var cm = CourierManager.I;
                var eco = EconomyManager.I;
                var clock = GameClock.I;
                if (cm == null || eco == null || clock == null) return;
                y.Basla();

                // u279: açıklama paragrafı görünür metin değil: başlığın ? rozetinde; önce sayılar
                string nasil = Sade.Depozito
                    ? Dil.L("Kuryeler ekipmanı ihtiyaç duyunca kendileri ister; bedeli depozito olarak kazançlarından kesilir. Eksikleri Kuryeler penceresinde yazar.") + "\n\n" +
                      Dil.L("Ekipman kısa vadede kârı düşürür ama gider olarak vergiden düşülür; hız, moral, puan ve daha az hastalık/kaza olarak geri döner. ") +
                      Dil.L("Kuryeler mevsime, yağmura ve dikkatlerine göre ister. Şirket depodan verir ya da depoda yoksa satın alır. ") +
                      Dil.L("Kurye ayrılırken ekipmanı iade ederse depozitosu geri ödenir ve ekipman depoya döner; iade etmezse depozito sende kalır. ") +
                      Dil.F("Yeni kuryeler işe başlarken {0} depozitoyla alır.", GameData.StarterKitText)
                    : Dil.L("Ekipmanı şirket verir: kuryeler ihtiyaç duyunca ister, depoda varsa oradan çıkar, yoksa satın alınır. Eksikleri Kuryeler penceresinde yazar.") + "\n\n" +
                      Dil.L("Ekipman kısa vadede kârı düşürür ama gider olarak vergiden düşülür; hız, moral, puan ve daha az hastalık/kaza olarak geri döner. ") +
                      Dil.L("Kuryeler mevsime, yağmura ve dikkatlerine göre ister. Ekipman şirketin malıdır: kurye ayrılırken çoğu zaman iade eder ve ekipman depoya döner, ") +
                      Dil.L("sıradaki kuryeye bedavaya verilir; iade etmezse o ekipman kayıptır. ") +
                      Dil.F("Yeni kuryeler işe başlarken {0} alır.", GameData.StarterKitText);
                y.Bolum(Dil.L("Ekipman"), nasil);

                long borc = 0;
                int depoToplam = 0, eksikToplam = 0, kirli = 0, yipranmis = 0;
                foreach (var oc in cm.Couriers)
                {
                    borc += oc.depositOwed;
                    if (oc.hygiene < Courier.HygieneLimit) kirli++;
                    if (oc.BagWorn) yipranmis++;
                }
                depo.Clear();
                foreach (var se in GameData.Equipment)
                {
                    int n = cm.gearStock[(int)se.kind];
                    depoToplam += n;
                    if (n > 0) depo.Add($"{n}× {se.name}");
                    foreach (var ec in cm.Couriers) if (!ec.Has(se.kind) && CourierManager.Usefulness(ec, se.kind) >= 0.5f) eksikToplam++;
                }

                y.KutularBasla();
                y.Kutu(Dil.L("Eksik"), eksikToplam.ToString(), Dil.L("işine yarayacak"), eksikToplam > 0 ? U.Uyari : U.Iyi,
                       Dil.L("Kuryelerin şu an işine yarayıp sahip olmadığı ekipman sayısı (mevsime ve araca göre)."));
                y.Kutu(Dil.L("Depo"), depoToplam.ToString(), Dil.L("parça"), null, depo.Count > 0 ? string.Join(", ", depo) : Dil.L("boş"));
                if (Sade.Hijyen) y.Kutu(Dil.L("Kirli çanta"), kirli.ToString(), Dil.F("{0} yıpranmış", yipranmis), kirli > 0 ? U.Uyari : (Color?)null,
                                        Dil.L("Çanta temizliği kuryenin kendi sorumluluğu: her gece temizler, titiz olanlar gün içinde de temizler. ") +
                                        Dil.L("Kirli çanta müşteri şikayeti ve düşük puan getirir; gün içinde kirlenenleri uyarabilirsin (ücretsiz, moral biraz düşer). ") +
                                        Dil.F("{0} teslimattan sonra çanta yıpranır, yenisi gerekir.", Courier.BagWornUses));
                else y.Kutu(Dil.L("Yıpranmış çanta"), yipranmis.ToString(), null, yipranmis > 0 ? U.Uyari : (Color?)null,
                            Dil.F("{0} teslimattan sonra termal çanta yıpranır; yenisi Kuryeler penceresinden alınır.", Courier.BagWornUses));
                if (Sade.Depozito || eco.depositsHeld > 0)
                    y.Kutu(Dil.L("Depozito"), Ft(eco.depositsHeld), Sade.Depozito ? Dil.F("kesilecek {0}", Ft(borc)) : null, null,
                           Dil.L("Elindeki depozito (iade borcu)"));
                y.KutularBitir();

                // Mevsim: tek satır (u279: sayılarla ayrıntı ekipman kartlarının ? rozetinde)
                switch (clock.Season)
                {
                    case Season.Kis: y.Uyari(Dil.L("Kış: montsuz kuryeler yavaşlar, hastalanır, morali her gün düşer.")); break;
                    case Season.Yaz: y.Uyari(Dil.L("Yaz: tişörtsüz kuryeler sıcakta yavaşlar, çabuk yorulur.")); break;
                    case Season.Sonbahar: y.Uyari(Dil.L("Sonbahar: yağmur sezonu, kış yaklaşıyor. Yağmurluk ve mont zamanı.")); break;
                    default: y.Uyari(Dil.L("İlkbahar: yağmur sezonu, yağmurluksuz kuryeler ıslanıp hastalanabilir.")); break;
                }
                if (Sade.Hijyen && kirli > 0)
                {
                    y.SatirBasla();
                    y.Dugme(Dil.L("Çantası kirli olanların hepsini uyar"), () => cm.WarnAllDirty(), true, "kucuk-dg");
                    y.SatirBitir();
                }

                // Ekipmanlar: kart başına ad + fiyat, tek satır fayda, üç küçük sayı, tek düğme
                y.Bolum(Dil.L("Ekipmanlar"), Dil.L("\"Hatırlat\" ücretsizdir: kuryenin 2 gün boyunca o ekipmanı isteme ihtimali artar."));
                foreach (var e in GameData.Equipment)
                {
                    var tur = e.kind;
                    int var_ = 0, lazim = 0;
                    foreach (var ec in cm.Couriers) { if (ec.Has(tur)) var_++; else if (CourierManager.Usefulness(ec, tur) >= 0.5f) lazim++; }
                    int stok = cm.gearStock[(int)tur];
                    y.KartBasla();
                    y.Tablo(new[] { $"<b>{e.name}</b>", Ft(e.price) }, false, null, null, Sade.Depozito ? Dil.L("Depozito") : null);
                    y.Kucuk(KisaFayda(tur));
                    y.Yardim(e.effect);
                    y.HapSatirBasla();
                    y.Hap(Dil.F("{0} kuryede", var_));
                    y.Hap(lazim > 0 ? Dil.F("{0} eksik", lazim) : Dil.L("eksik yok"), lazim > 0 ? "uyari" : "iyi",
                          Dil.L("Şu an işine yarayıp bu ekipmanı olmayan kurye sayısı."));
                    y.Hap(Dil.F("depoda {0}", stok));
                    y.HapSatirBitir();
                    if (lazim > 0) y.Dugme(Dil.L("Eksik olanlara hatırlat"), () => cm.RemindAll(tur), true, "kucuk-dg");
                    y.KartBitir();
                }

                // Kurye bazında: seyrek bakılır, kapalı bölüm (başlığında seçili kurye ve eksik sayısı)
                if (ui.selectedCourier == null || !cm.Couriers.Contains(ui.selectedCourier))
                    ui.selectedCourier = cm.Couriers.Count > 0 ? cm.Couriers[0] : null;
                var sc = ui.selectedCourier;
                var cezalar = sc != null ? sc.ActivePenalties() : null;
                string sag = sc == null ? null : cezalar.Count == 0 ? Dil.F("{0}: eksik yok", sc.ShortName) : Dil.F("{0}: {1} uyarı", sc.ShortName, cezalar.Count);
                if (y.KatlanirBasla("ekipman-kurye", Dil.L("Kurye bazında"), sag))
                {
                    kuryeAdlari.Clear();
                    foreach (var c in cm.Couriers) kuryeAdlari.Add(c.ShortName);
                    y.Secim(kuryeAdlari, sc != null ? cm.Couriers.IndexOf(sc) : -1,
                            v => { if (v >= 0 && v < cm.Couriers.Count) ui.selectedCourier = cm.Couriers[v]; }, true);
                    if (sc != null)
                    {
                        foreach (var p in cezalar) y.Uyari(p);
                        y.HapSatirBasla();
                        foreach (var e in GameData.Equipment)
                        {
                            if (!sc.Has(e.kind)) continue;
                            y.Hap("✓ " + e.name + (Sade.Depozito && sc.depositGear != null && sc.depositGear.Contains(e.kind) ? Dil.L(" (depozitolu)") : ""), "iyi");
                        }
                        y.HapSatirBitir();
                        y.SatirBasla();
                        foreach (var e in GameData.Equipment)
                        {
                            if (sc.Has(e.kind)) continue;
                            var tur = e.kind;
                            var kurye = sc;
                            bool hatirlatildi = clock.TotalMinutes < sc.gearNudgeUntil;
                            y.Dugme(hatirlatildi ? Dil.F("{0}: hatırlatıldı", e.name) : Dil.F("Hatırlat: {0}", e.name),
                                    () => cm.RemindGear(kurye, tur), !hatirlatildi, "kucuk-dg");
                        }
                        y.SatirBitir();
                    }
                }
                y.KatlanirBitir();
                y.Bitir();
            }
        }
    }
}
