using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>
    /// Sanal mutfak sekmesi (İşletme > Mutfak; UI Toolkit). Kapalıyken: ne olduğu, kilit ve "Mutfağı kur". Açıkken: bugünün sayıları,
    /// marka marka popülerlik, menü seviyesi ve sipariş; menü geliştirme ve yeni marka düğmeleri. Veri SanalMutfak'tan.
    /// </summary>
    public partial class GameUI
    {
        class UiMutfak : UiSekme
        {
            Yazici y;

            protected override void Kur() { y = new Yazici(ui, kok); }

            public override void Yenile()
            {
                var sm = SanalMutfak.I;
                if (sm == null || GameClock.I == null) return;
                y.Basla();
                y.Yazi(Dil.L("Sadece uygulamada satılan kendi yemek markaların, tek bir mutfakta. Komisyon yok, sepetin tamamı senin."));
                y.Yardim(Dil.F("Malzeme sepetin %{0:0}'si, her teslimatta gider yazılır. Mutfağın kira ve enerjisi günde {1}, ", SanalMutfak.GidaOrani * 100f, Ft(SanalMutfak.GunlukKira)) +
                         Dil.F("her marka için bir aşçı günde {0}. Yeni marka 0,6 popülerlikle başlar; her gün biraz artar, iyi puan yükseltir, ", Ft(SanalMutfak.AsciGunluk)) +
                         Dil.L("kötü puan düşürür. Menü geliştirme talebi ve müşteri puanını artırır. Siparişler normal yemek siparişi gibi kuryelere gider."));

                if (!sm.IsOpen)
                {
                    string kilit = sm.KilitNedeni;
                    y.KutularBasla();
                    y.Kutu(Dil.L("Kurulum"), Ft(SanalMutfak.KurulumBedeli), Dil.L("ilk marka dahil"));
                    y.Kutu(Dil.L("Günlük gider"), Ft(SanalMutfak.GunlukKira + SanalMutfak.AsciGunluk), Dil.L("kira + 1 aşçı"));
                    y.Kutu(Dil.L("Markalar"), SanalMutfak.Markalar.Length.ToString(), Dil.F("yenisi {0}", Ft(SanalMutfak.MarkaBedeli)));
                    y.KutularBitir();
                    foreach (var t in SanalMutfak.Markalar) y.KV(t.ad, Dil.F("{0} · sepet {1}–{2}", t.tur, Ft(t.sepetMin), Ft(t.sepetMax)));
                    if (kilit.Length > 0) y.Uyari(Dil.F("Kilitli: {0}.", kilit));
                    y.Dugme(Dil.F("Mutfağı kur ({0})", Ft(SanalMutfak.KurulumBedeli)), () => ui.AskConfirm(Dil.L("Sanal mutfak kur"),
                            Dil.F("Şehirde bir mutfak kiralanır, ekipman alınır ve ilk markan {0} uygulamada açılır. ", SanalMutfak.Markalar[0].ad) +
                            Dil.F("Bedel {0}, günlük gider {1}.", Ft(SanalMutfak.KurulumBedeli), Ft(SanalMutfak.GunlukKira + SanalMutfak.AsciGunluk)),
                            Dil.L("Evet, kur"), () => sm.Kur()),
                        kilit.Length == 0 && EconomyManager.I.FreeCash >= SanalMutfak.KurulumBedeli);
                    y.Bitir();
                    return;
                }

                long dunNet = sm.dunSatis - sm.dunMalzeme - sm.dunGider;
                y.KutularBasla();
                y.Kutu(Dil.L("Bugün"), Dil.F("{0} sipariş", sm.bugunSiparis), Ft(sm.bugunSatis));
                y.Kutu(Dil.L("Dün net"), Ft(dunNet), Dil.F("satış {0} − malzeme {1} − gider {2}", Ft(sm.dunSatis), Ft(sm.dunMalzeme), Ft(sm.dunGider)), MoneyColor(dunNet));
                y.Kutu(Dil.L("Günlük gider"), Ft(sm.GunlukGider), Dil.F("{0} aşçı", sm.Acik.Count));
                y.Kutu(Dil.L("Toplam"), Dil.F("{0} sipariş", sm.toplamSiparis), Ft(sm.toplamSatis - sm.toplamMalzeme - sm.toplamGider) + " net");
                y.KutularBitir();
                y.Kucuk(Dil.F("Mutfak: {0} · {1}. gün · açık 10:00–23:00 (hafta sonu 24:00)", CityMap.DistrictOf(sm.Acik[0].shop.tile), GameClock.I.Day - sm.acilisGunu + 1));

                foreach (var m in sm.Acik)
                {
                    y.KartBasla();
                    y.Baslik($"{m.T.ad} · {m.T.tur}");
                    y.Cubuk(Dil.L("Popülerlik"), Mathf.Clamp01(m.populerlik / SanalMutfak.EnFazlaPopulerlik), m.populerlik >= 1f ? U.Iyi : m.populerlik >= 0.6f ? UITheme.Accent : U.Uyari, $"{m.populerlik:0.00}");
                    y.Kucuk(Dil.F("Menü {0}/3 · bugün {1} sipariş ({2}) · toplam {3} · puan +{4:0.0}", m.menu, m.bugunSiparis, Ft(m.bugunSatis), m.siparis, 0.1f * (m.menu - 1)));
                    var mm = m;
                    if (m.menu < 3)
                        y.Dugme(Dil.F("Menüyü geliştir: {0}. seviye ({1})", m.menu + 1, Ft(sm.MenuBedel(m))), () => sm.MenuGelistir(mm),
                                EconomyManager.I.FreeCash >= sm.MenuBedel(m), "kucuk-dg");
                    y.KartBitir();
                }
                int sira = sm.SiradakiMarka;
                if (sira >= 0)
                {
                    var t = SanalMutfak.Markalar[sira];
                    y.Dugme(Dil.F("Yeni marka aç: {0} ({1}) · {2}", t.ad, t.tur, Ft(SanalMutfak.MarkaBedeli)), () => ui.AskConfirm(Dil.L("Yeni sanal marka"),
                            Dil.F("{0} aynı mutfakta açılır: sepet {1}–{2}, bir aşçı daha (günde {3}).", t.ad, Ft(t.sepetMin), Ft(t.sepetMax), Ft(SanalMutfak.AsciGunluk)),
                            Dil.L("Evet, aç"), () => sm.MarkaAc()),
                        EconomyManager.I.FreeCash >= SanalMutfak.MarkaBedeli);
                }
                y.Bitir();
            }
        }
    }
}
