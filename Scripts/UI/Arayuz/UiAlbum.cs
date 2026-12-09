using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>
    /// u184: Ustalık albümü sekmesi (Hedefler > Albüm; UI Toolkit). Sayfa sayfa kartlar: açılanlar altın, bonusuyla; kapalılar
    /// soru işaretiyle, koşulu ve gösterilebiliyorsa bu döngüdeki ilerlemesiyle. Altta açılmış bütün kalıcı bonusların toplamı.
    /// Kartlar UstalikAlbumu.cs'te. Saniyede bir yenilenir.
    /// </summary>
    public partial class GameUI
    {
        class UiAlbum : UiSekme
        {
            Yazici y;
            float sonYenileme = -10f;

            static readonly Color Altin = new Color(0.95f, 0.75f, 0.3f);
            static readonly Color Kapali = new Color(0.55f, 0.55f, 0.62f);

            protected override void Kur() { y = new Yazici(ui, kok); y.KutuSutun = 2; }

            public override void Acildi() { sonYenileme = -10f; }

            public override void Yenile()
            {
                if (Time.unscaledTime - sonYenileme < 1f) return;
                sonYenileme = Time.unscaledTime;
                var kartlar = UstalikAlbumu.Kartlar;
                y.Basla();
                y.Yazi(Dil.F("{0} / {1} kart açıldı.", UstalikAlbumu.AcikSayisi, kartlar.Count));
                y.Yardim(Dil.L("Albüm kartları oynadıkça kendiliğinden gelmez: her biri tek döngüde zor bir iş ister. Açılan kart iflasta ve satışta silinmez, ") +
                         Dil.L("küçük bir kalıcı bonus verir; bir sayfa tamamlanınca sayfa bonusu da gelir.") +
                         (UstalikAlbumu.Etkin ? "" : " " + Dil.L("Bu oyunda albüm işlemiyor: kartlar yalnız Klasik oyunda (otomatik test dışında) açılır.")));
                y.Cubuk(Dil.L("Albüm"), kartlar.Count > 0 ? UstalikAlbumu.AcikSayisi / (float)kartlar.Count : 0f, Altin,
                        $"{UstalikAlbumu.AcikSayisi} / {kartlar.Count}");

                var sayfalar = UstalikAlbumu.Sayfalar;
                for (int s = 0; s < sayfalar.Count; s++)
                {
                    int n = 0, a = 0;
                    foreach (var k in kartlar) if (k.sayfa == s) { n++; if (UstalikAlbumu.AcikMi(k.id)) a++; }
                    bool tamam = UstalikAlbumu.SayfaTamam(s);
                    y.Bolum($"{sayfalar[s].ad} · {a}/{n}",
                            tamam ? Dil.F("Sayfa tamam: {0}.", sayfalar[s].bonusYazi) : Dil.F("Sayfa bonusu: {0}.", sayfalar[s].bonusYazi));
                    y.KutularBasla();
                    foreach (var k in kartlar)
                    {
                        if (k.sayfa != s) continue;
                        if (UstalikAlbumu.AcikMi(k.id))
                            y.Kutu(k.ad, "★", k.bonusYazi, Altin, k.kosul);
                        else
                        {
                            string alt = k.kosul;
                            if (k.ilerleme != null && UstalikAlbumu.Etkin)
                            {
                                float v = 0f;
                                try { v = Mathf.Clamp01(k.ilerleme()); } catch { }
                                if (v > 0f) alt += " " + Dil.F("(şimdi %{0:0})", v * 100f);
                            }
                            y.Kutu(k.ad, "?", alt, Kapali, Dil.F("Bonus: {0}", k.bonusYazi));
                        }
                    }
                    y.KutularBitir();
                }
                y.Bitir();
            }
        }
    }
}
