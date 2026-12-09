using System.Collections.Generic;
using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>
    /// Ekipman penceresi (UI Toolkit, Yazıcı ile). İçerik IMGUI'deki DrawEquipment ile aynı: mevsim uyarısı, depo ve depozito,
    /// çanta hijyeni, kurye seçimi ve eksikleri, her ekipman için kart (kimde var, kime yarar, hatırlat).
    /// </summary>
    public partial class GameUI
    {
        class UiEkipman : UiSekme
        {
            Yazici y;
            readonly List<string> kuryeAdlari = new List<string>();
            readonly List<string> depo = new List<string>();

            protected override void Kur() { y = new Yazici(ui, kok); }

            public override void Yenile()
            {
                var cm = CourierManager.I;
                var eco = EconomyManager.I;
                var clock = GameClock.I;
                if (cm == null || eco == null || clock == null) return;
                y.Basla();

                switch (clock.Season)
                {
                    case Season.Kis: y.Uyari(Dil.L("Kış: montsuz kuryeler yavaşlar, hastalanır, morali her gün düşer.")); break;
                    case Season.Yaz: y.Uyari(Dil.L("Yaz: tişörtsüz kuryeler sıcakta yavaşlar, çabuk yorulur.")); break;
                    case Season.Sonbahar: y.Uyari(Dil.L("Sonbahar: yağmur sezonu, kış yaklaşıyor. Yağmurluk ve mont zamanı.")); break;
                    default: y.Uyari(Dil.L("İlkbahar: yağmur sezonu, yağmurluksuz kuryeler ıslanıp hastalanabilir.")); break;
                }
                if (Sade.Depozito)
                {
                    y.Yazi(Dil.L("Kuryeler ekipmanı ihtiyaç duyunca kendileri ister; bedeli depozito olarak kazançlarından kesilir. Eksikleri Kuryeler penceresinde yazar."));
                    y.Yardim(Dil.L("Ekipman kısa vadede kârı düşürür ama gider olarak vergiden düşülür; hız, moral, puan ve daha az hastalık/kaza olarak geri döner. ") +
                             Dil.L("Kuryeler mevsime, yağmura ve dikkatlerine göre ister. Şirket depodan verir ya da depoda yoksa satın alır. ") +
                             Dil.L("Kurye ayrılırken ekipmanı iade ederse depozitosu geri ödenir ve ekipman depoya döner; iade etmezse depozito sende kalır. ") +
                             Dil.F("Yeni kuryeler işe başlarken {0} depozitoyla alır.", GameData.StarterKitText));
                }
                else
                {
                    y.Yazi(Dil.L("Ekipmanı şirket verir: kuryeler ihtiyaç duyunca ister, depoda varsa oradan çıkar, yoksa satın alınır. Eksikleri Kuryeler penceresinde yazar."));
                    y.Yardim(Dil.L("Ekipman kısa vadede kârı düşürür ama gider olarak vergiden düşülür; hız, moral, puan ve daha az hastalık/kaza olarak geri döner. ") +
                             Dil.L("Kuryeler mevsime, yağmura ve dikkatlerine göre ister. Ekipman şirketin malıdır: kurye ayrılırken çoğu zaman iade eder ve ekipman depoya döner, ") +
                             Dil.L("sıradaki kuryeye bedavaya verilir; iade etmezse o ekipman kayıptır. ") +
                             Dil.F("Yeni kuryeler işe başlarken {0} alır.", GameData.StarterKitText));
                }

                long borc = 0;
                foreach (var oc in cm.Couriers) borc += oc.depositOwed;
                depo.Clear();
                foreach (var se in GameData.Equipment) if (cm.gearStock[(int)se.kind] > 0) depo.Add($"{cm.gearStock[(int)se.kind]}× {se.name}");
                y.Bosluk(4);
                if (Sade.Depozito || eco.depositsHeld > 0) y.KV(Dil.L("Elindeki depozito (iade borcu)"), Ft(eco.depositsHeld));
                if (Sade.Depozito) y.KV(Dil.L("Kuryelerden kesilecek"), Ft(borc));
                y.KV(Dil.L("Depo"), depo.Count > 0 ? string.Join(", ", depo) : Dil.L("boş"));
                y.Kucuk(Dil.L("\"Hatırlat\" ücretsizdir: kuryenin 2 gün boyunca o ekipmanı isteme ihtimali artar."));

                // Çanta
                int kirli = 0, yipranmis = 0;
                foreach (var hc in cm.Couriers) { if (hc.hygiene < Courier.HygieneLimit) kirli++; if (hc.BagWorn) yipranmis++; }
                if (Sade.Hijyen)
                {
                    y.Bolum(Dil.L("Çanta hijyeni"),
                        Dil.L("Çanta temizliği kuryenin kendi sorumluluğu: her gece temizler, titiz olanlar gün içinde de temizler. ") +
                        Dil.L("Kirli çanta müşteri şikayeti ve düşük puan getirir; gün içinde kirlenenleri uyarabilirsin (ücretsiz, moral biraz düşer). ") +
                        Dil.F("{0} teslimattan sonra çanta yıpranır, yenisi gerekir.", Courier.BagWornUses));
                    y.Yazi(Dil.F("{0} kuryenin çantası kirli · {1} çanta yıpranmış", kirli, yipranmis), kirli > 0 ? "uyari-renk" : null);
                    y.SatirBasla();
                    y.Dugme(Dil.L("Çantası kirli olanların hepsini uyar"), () => cm.WarnAllDirty(), kirli > 0, "kucuk-dg");
                    y.SatirBitir();
                }
                else
                {
                    y.Bolum(Dil.L("Çanta yıpranması"), Dil.F("{0} teslimattan sonra termal çanta yıpranır; yenisi Kuryeler penceresinden alınır.", Courier.BagWornUses));
                    y.Yazi(yipranmis > 0 ? Dil.F("{0} çanta yıpranmış", yipranmis) : Dil.L("Yıpranmış çanta yok"), yipranmis > 0 ? "uyari-renk" : null);
                }

                // Kurye seçimi
                if (ui.selectedCourier == null || !cm.Couriers.Contains(ui.selectedCourier))
                    ui.selectedCourier = cm.Couriers.Count > 0 ? cm.Couriers[0] : null;
                var sc = ui.selectedCourier;
                y.Bolum(Dil.L("Kurye bazında"));
                kuryeAdlari.Clear();
                foreach (var c in cm.Couriers) kuryeAdlari.Add(c.ShortName);
                y.Secim(kuryeAdlari, sc != null ? cm.Couriers.IndexOf(sc) : -1,
                        v => { if (v >= 0 && v < cm.Couriers.Count) ui.selectedCourier = cm.Couriers[v]; }, true);
                if (sc != null)
                {
                    var cezalar = sc.ActivePenalties();
                    if (cezalar.Count == 0) y.Yazi(Dil.F("{0}: eksik yok.", sc.ShortName));
                    foreach (var p in cezalar) y.Uyari(p);   // u174: oyunsu görünümde her uyarı kendi kutusunda (madde işareti yok)
                }

                // Ekipmanlar
                foreach (var e in GameData.Equipment)
                {
                    var tur = e.kind;
                    int var_ = 0, lazim = 0;
                    foreach (var ec in cm.Couriers) { if (ec.Has(tur)) var_++; else if (CourierManager.Usefulness(ec, tur) >= 0.5f) lazim++; }
                    y.KartBasla();
                    y.Baslik($"{e.name} — {(Sade.Depozito ? "depozito" : Dil.L("fiyatı"))} {Ft(e.price)}");
                    y.Kucuk(e.effect);
                    y.Yazi(Dil.F("{0} kuryede var · şu an işine yarayıp eksik olan: {1} · depoda {2}", var_, lazim, cm.gearStock[(int)tur]),
                           lazim > 0 ? "kucuk uyari-renk" : "kucuk soluk");
                    y.SatirBasla();
                    if (sc != null)
                    {
                        if (sc.Has(tur))
                            y.Kucuk(Dil.F("{0}: var", sc.ShortName) + (Sade.Depozito && sc.depositGear != null && sc.depositGear.Contains(tur) ? Dil.L(" (depozitolu)") : ""));
                        else if (clock.TotalMinutes < sc.gearNudgeUntil) y.Kucuk(Dil.F("{0}'a hatırlatıldı", sc.ShortName));
                        else
                        {
                            var kurye = sc;
                            y.Dugme(Dil.F("{0}'a hatırlat", sc.ShortName), () => cm.RemindGear(kurye, tur), true, "kucuk-dg");
                        }
                    }
                    y.Dugme(Dil.L("Eksik olanlara hatırlat"), () => cm.RemindAll(tur), true, "kucuk-dg");
                    y.SatirBitir();
                    y.KartBitir();
                }
                y.Bitir();
            }
        }
    }
}
