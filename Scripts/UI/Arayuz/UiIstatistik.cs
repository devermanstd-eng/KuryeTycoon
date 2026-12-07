using System.Collections.Generic;
using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>
    /// İstatistikler (Grafik) penceresi (UI Toolkit; eski IMGUI DrawStatistics yerine). Üstte (kaymaz) Günlük · Haftalık · Aylık.
    /// Dönemin özeti sayı kutularında (net kâr ve günlük ortalaması, teslimat, iptal + kaçan oranı, en iyi dönem);
    /// altında sekiz grafik (Painter2D): net kâr, gelir, gider, teslimat, iptal + kaçan (çubuk), itibar, kurye, kasa (çizgi).
    /// Üstüne gelince o dönemin değeri grafiğin başlığında yazar. Veriler StatsHistory'den, gruplama BuildStats ile.
    /// </summary>
    public partial class GameUI
    {
        class UiIstatistik : UiSekme
        {
            Yazici y;
            U.Secenekler donem;
            int sonGunSayisi = -1, sonDonem = -1;

            protected override void Kur()
            {
                donem = U.SecenekEkle(Ust(), new[] { Dil.L("Günlük"), Dil.L("Haftalık"), Dil.L("Aylık") }, () => ui.statPeriod, v => { ui.statPeriod = v; Yenile(); });
                donem.kok.style.marginTop = 2;
                donem.kok.style.marginBottom = 8;
                y = new Yazici(ui, kok);
            }

            public override void Acildi() { sonGunSayisi = -1; }

            public override void Yenile()
            {
                var h = StatsHistory.I;
                if (h == null) return;
                donem.Yenile();
                // Veriler gece bir kez değişir: gün sayısı ya da dönem değişmediyse yeniden çizmeye gerek yok
                if (h.Days.Count == sonGunSayisi && ui.statPeriod == sonDonem) return;
                sonGunSayisi = h.Days.Count;
                sonDonem = ui.statPeriod;
                y.Basla();
                y.Yazi(Dil.L("Şirketinin gidişatı: kâr, teslimat, iptal, itibar, kurye ve kasa."));
                y.Yardim(Dil.L("Veriler her gece gün sonunda kaydedilir. Haftalık ve aylık görünümde değerler toplanır (itibar, kurye ve kasa dönem sonundaki değerdir). ") +
                         Dil.L("Grafiğin üstüne gelince o dönemin değeri başlıkta yazar."));
                if (h.Days.Count == 0)
                {
                    y.Kucuk(Dil.L("Grafikler ilk gün sonundan sonra görünür."));
                    y.Bitir();
                    return;
                }

                var satirlar = ui.BuildStats(h.Days, ui.statPeriod);
                string birim = ui.statPeriod == 0 ? Dil.L("gün") : ui.statPeriod == 1 ? "hafta" : "ay";
                long net = 0, gelir = 0, gider = 0;
                int teslimat = 0, kayip = 0, gunler = 0;
                StatRow enIyi = null;
                foreach (var r in satirlar)
                {
                    net += r.net; gelir += r.income; gider += r.expenses;
                    teslimat += r.deliveries; kayip += r.cancelled + r.lost; gunler += r.days;
                    if (enIyi == null || r.net > enIyi.net) enIyi = r;
                }
                float kayipOrani = teslimat + kayip > 0 ? kayip / (float)(teslimat + kayip) : 0f;
                y.KutularBasla();
                y.Kutu(Dil.F("Net kâr · son {0} {1}", satirlar.Count, birim), Ft(net), Dil.F("günde {0}", Ft(gunler > 0 ? net / gunler : 0)), MoneyColor(net),
                       Dil.F("Gelir {0} · gider {1} ({2} gün)", Ft(gelir), Ft(gider), gunler));
                y.Kutu(Dil.L("Teslimat"), teslimat.ToString(), Dil.F("günde ~{0:0.#}", (gunler > 0 ? teslimat / (float)gunler : 0f)));
                y.Kutu(Dil.L("İptal + kaçan"), $"%{kayipOrani * 100f:0.#}", Dil.F("{0} sipariş", kayip), kayipOrani > 0.1f ? U.Kotu : kayipOrani > 0.05f ? U.Uyari : (Color?)null);
                if (enIyi != null) y.Kutu(Dil.F("En iyi {0}", birim), Ft(enIyi.net), enIyi.label, MoneyColor(enIyi.net));
                y.KutularBitir();

                var etiket = satirlar.ConvertAll(r => r.label);
                System.Func<float, string> para = v => Ft((long)v);
                System.Func<float, string> sayi = v => v.ToString("0");
                Cubuk("net", Dil.L("Net kâr"), satirlar.ConvertAll(r => (float)r.net), etiket, U.Iyi, para);
                Cubuk("gelir", Dil.L("Gelir"), satirlar.ConvertAll(r => (float)r.income), etiket, new Color(0.45f, 0.75f, 1f), para);
                Cubuk("gider", Dil.L("Gider"), satirlar.ConvertAll(r => (float)r.expenses), etiket, new Color(1f, 0.6f, 0.35f), para);
                Cubuk("teslimat", Dil.L("Teslimat"), satirlar.ConvertAll(r => (float)r.deliveries), etiket, new Color(0.4f, 0.75f, 1f), sayi);
                Cubuk("kayip", Dil.L("İptal + kaçan sipariş"), satirlar.ConvertAll(r => (float)(r.cancelled + r.lost)), etiket, U.Kotu, sayi);
                Cizgi("itibar", Dil.L("İtibar (dönem sonu)"), satirlar.ConvertAll(r => r.reputation), etiket, new Color(1f, 0.8f, 0.3f), v => v.ToString("0.00"), 1f, 5f);
                Cizgi("kurye", Dil.L("Kurye sayısı"), satirlar.ConvertAll(r => (float)r.couriers), etiket, new Color(0.7f, 0.6f, 1f), sayi);
                Cizgi("kasa", Dil.L("Kasa (dönem sonu)"), satirlar.ConvertAll(r => (float)r.cash), etiket, new Color(0.35f, 0.85f, 0.75f), para);
                y.Bitir();
            }

            void Cubuk(string anahtar, string ad, List<float> degerler, List<string> etiketler, Color renk, System.Func<float, string> bicim) =>
                y.Ozel(anahtar, () => new GrafikKutu()).Ayarla(ad, degerler, etiketler, true, renk, U.Kotu, bicim);

            void Cizgi(string anahtar, string ad, List<float> degerler, List<string> etiketler, Color renk, System.Func<float, string> bicim,
                       float min = 0f, float max = -1f) =>
                y.Ozel(anahtar, () => new GrafikKutu()).Ayarla(ad, degerler, etiketler, false, renk, renk, bicim, min, max);
        }
    }
}
