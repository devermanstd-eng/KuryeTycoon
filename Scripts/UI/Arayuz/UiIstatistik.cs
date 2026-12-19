using System.Collections.Generic;
using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>
    /// İstatistikler (Grafik) penceresi (UI Toolkit; eski IMGUI DrawStatistics yerine). Üstte (kaymaz) Günlük · Haftalık · Aylık.
    /// Dönemin özeti sayı kutularında (net kâr ve günlük ortalaması, teslimat, iptal + kaçan oranı, en iyi dönem);
    /// altında sekiz grafik (Painter2D): net kâr ve teslimat açık; gelir / gider / kasa, iptal + kaçan, itibar / kurye katlanır bölümlerde (u312).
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
                // (u312: katlanır başlığa tıklanınca beklemeden yeniden çizilir)
                if (!Yazici.HemenYenile && h.Days.Count == sonGunSayisi && ui.statPeriod == sonDonem) return;
                sonGunSayisi = h.Days.Count;
                sonDonem = ui.statPeriod;
                y.Basla();
                // u312: giriş başlığın ? rozetinde
                y.Bolum(Dil.L("Grafik"), Dil.L("Şirketinin gidişatı: kâr, teslimat, iptal, itibar, kurye ve kasa.") + "\n\n" +
                        Dil.L("Veriler her gece gün sonunda kaydedilir. Haftalık ve aylık görünümde değerler toplanır (itibar, kurye ve kasa dönem sonundaki değerdir). ") +
                        Dil.L("Grafiğin üstüne gelince o dönemin değeri başlıkta yazar."));
                if (h.Days.Count == 0)
                {
                    y.Yazi(Dil.L("Grafikler ilk gün sonundan sonra görünür."), "bos-durum");
                    y.Bitir();
                    return;
                }

                var satirlar = ui.BuildStats(h.Days, ui.statPeriod);
                string birim = ui.statPeriod == 0 ? Dil.L("gün") : ui.statPeriod == 1 ? Dil.L("hafta") : Dil.L("ay");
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
                // u312: birim tekil ("en iyi hafta"; "En iyi {0}" + çoğul birim bazı dillerde bozuk çıkıyordu)
                string enIyiAd = ui.statPeriod == 0 ? Dil.L("En iyi gün") : ui.statPeriod == 1 ? Dil.L("En iyi hafta") : Dil.L("En iyi ay");
                if (enIyi != null) y.Kutu(enIyiAd, Ft(enIyi.net), enIyi.label, MoneyColor(enIyi.net));
                y.KutularBitir();

                var etiket = satirlar.ConvertAll(r => r.label);
                System.Func<float, string> para = v => Ft((long)v);
                System.Func<float, string> sayi = v => v.ToString("0");
                // u312: en çok bakılan iki grafik açık; gelir / gider / kasa, kayıp siparişler, itibar / kurye katlanır bölümlerde
                // (başlıkta son dönemin değeri)
                var son = satirlar.Count > 0 ? satirlar[satirlar.Count - 1] : null;
                Cubuk("net", Dil.L("Net kâr"), satirlar.ConvertAll(r => (float)r.net), etiket, U.Iyi, para);
                Cubuk("teslimat", Dil.L("Teslimat"), satirlar.ConvertAll(r => (float)r.deliveries), etiket, new Color(0.4f, 0.75f, 1f), sayi);
                if (y.KatlanirBasla("grafik-para", Dil.L("Gelir, gider ve kasa"), son != null ? Dil.F("kasa {0}", Ft(son.cash)) : null))
                {
                    Cubuk("gelir", Dil.L("Gelir"), satirlar.ConvertAll(r => (float)r.income), etiket, new Color(0.45f, 0.75f, 1f), para);
                    Cubuk("gider", Dil.L("Gider"), satirlar.ConvertAll(r => (float)r.expenses), etiket, new Color(1f, 0.6f, 0.35f), para);
                    Cizgi("kasa", Dil.L("Kasa (dönem sonu)"), satirlar.ConvertAll(r => (float)r.cash), etiket, new Color(0.35f, 0.85f, 0.75f), para);
                }
                y.KatlanirBitir();
                if (y.KatlanirBasla("grafik-kayip", Dil.L("İptal + kaçan sipariş"), son != null ? (son.cancelled + son.lost).ToString() : null))
                    Cubuk("kayip", Dil.L("İptal + kaçan sipariş"), satirlar.ConvertAll(r => (float)(r.cancelled + r.lost)), etiket, U.Kotu, sayi);
                y.KatlanirBitir();
                if (y.KatlanirBasla("grafik-sirket", Dil.L("İtibar ve kurye sayısı"), son != null ? Dil.F("itibar {0:0.00} · {1} kurye", son.reputation, son.couriers) : null))
                {
                    Cizgi("itibar", Dil.L("İtibar (dönem sonu)"), satirlar.ConvertAll(r => r.reputation), etiket, new Color(1f, 0.8f, 0.3f), v => v.ToString("0.00"), 1f, 5f);
                    Cizgi("kurye", Dil.L("Kurye sayısı"), satirlar.ConvertAll(r => (float)r.couriers), etiket, new Color(0.7f, 0.6f, 1f), sayi);
                }
                y.KatlanirBitir();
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
