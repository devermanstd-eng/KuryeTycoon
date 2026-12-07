using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Canlı bakkalın (World/BakkalCanli) dükkân kartındaki bölümü (UI Toolkit; bina kartının içinde, UiBinaKarti.BinaDukkan çağırır):
    /// bugünkü siparişler ve kazanç (gerçek sipariş verisi), raf doluluğu ve içerideki müşteri (görsel), canlı pencere
    /// (ikinci kamera), "İçeri gir" kamerası, tıklanan nesnenin bilgisi ve kozmetik süsler.
    /// Süsler yalnız görseldir: para harcamaz, sipariş süresini değiştirmez, kayda girmez (PlayerPrefs).
    /// </summary>
    public partial class GameUI
    {
        void BakkalKarti(Yazici y, Shop s)
        {
            var b = BakkalCanli.Bul(s);
            if (b == null) return;
            var z = b.OzetAl();
            bool iceride = BakkalCanli.Iceride == b;

            y.Bolum(Dil.L("Dükkânın içi"));
            // Canlı pencere: içeriden küçük görüntü (içerideyken ana kamera zaten orada)
            var doku = iceride ? null : b.PencereDoku();
            var resim = y.Ozel("bakkal-pencere", () =>
            {
                var r = new Image { scaleMode = ScaleMode.ScaleAndCrop };
                r.style.height = 150f;
                r.style.marginTop = 4f;
                r.style.marginBottom = 6f;
                r.pickingMode = PickingMode.Ignore;
                return r;
            });
            if (resim.image != doku) resim.image = doku;
            U.Goster(resim, doku != null);

            y.KutularBasla();
            y.Kutu(Dil.L("Bugün"), Dil.F("{0} sipariş", z.bugun), Dil.F("{0} teslim · {1} yolda", z.teslim, z.yolda));
            y.Kutu(Dil.L("Bugünkü kazanç"), Ft(z.kazanc), Dil.L("teslim edilenlerden"));
            y.Kutu(Dil.L("Tezgâh"), z.hazir > 0 ? Dil.F("{0} poşet hazır", z.hazir) : Dil.L("boş"), z.hazirlaniyor > 0 ? Dil.F("{0} hazırlanıyor", z.hazirlaniyor) : Dil.L("hazırlanan yok"),
                   z.hazir > 0 ? U.Iyi : (Color?)null);
            y.Kutu(Dil.L("İçeride"), z.simule ? Dil.F("{0} müşteri", z.musteri) : "—", z.simule ? (z.acik ? Dil.L("şu an") : Dil.L("kapalı")) : Dil.L("yaklaşınca görünür"));
            y.KutularBitir();
            Color stokRenk = z.stok > 0.5f ? U.Iyi : z.stok > 0.25f ? U.Hardal : U.Uyari;
            y.Cubuk(Dil.L("Raf doluluğu"), z.stok, stokRenk, $"%{z.stok * 100f:0}");
            y.Kucuk(z.tedarik ? Dil.L("Tedarik kamyoneti arka kapıda: koliler iniyor, raflar doluyor.")
                              : !z.acik ? Dil.L("Dükkân kapalı: kepenkler inik.") : Dil.L("Raflar gün içinde boşalır; her sabah 06:30'da tedarik gelir."));

            if (iceride)
            {
                y.Kucuk(Dil.L("İçeridesin: fareyle sürükle ya da ok tuşlarıyla etrafa bak, Tab ile yer değiştir, Esc ile çık."));
                for (int i = 0; i < BakkalCanli.BakisAd.Length; i++)
                {
                    int no = i;
                    y.Dugme(Dil.L("Bakış: ") + BakkalCanli.BakisAd[i], () => b.BakisSec(no), b.Bakis != i, "kucuk-dg");
                }
                // Tanı: bu satır Console'da görünmüyorsa tıklama düğmeye hiç ulaşmıyor demektir (ekranın üstündeki düğme ayrı çalışır)
                y.Dugme(Dil.L("Dışarı çık"), () => { Debug.Log("Kurye Tycoon · bakkal kartı: 'Dışarı çık' tıklandı"); IceriBakis.Cik(); }, true, "vurgu");
                return;
            }
            y.Dugme(Dil.L("İçeri gir"), () => b.IceriGir(), true, "vurgu");

            // Tıklanan nesne ve süsler
            var n = b.SeciliNesne;
            if (n == BakkalCanli.Nesne.Yok)
            {
                y.Kucuk(Dil.L("İçerideki raflara, kasaya, soğutuculara ya da vitrine tıklayabilirsin."));
                return;
            }
            y.Bolum(n == BakkalCanli.Nesne.Raf ? Dil.L("Raflar") : n == BakkalCanli.Nesne.Kasa ? Dil.L("Kasa") : n == BakkalCanli.Nesne.Sogutucu ? Dil.L("Soğutucular") : Dil.L("Vitrin"));
            switch (n)
            {
                case BakkalCanli.Nesne.Raf:
                    y.Kucuk(Dil.F("Üç orta raf ve duvar rafı. Doluluk %{0:0}: satış ve siparişlerle boşalır, sabah tedarikle dolar.", z.stok * 100f));
                    break;
                case BakkalCanli.Nesne.Kasa:
                    y.Kucuk(z.hazir > 0 ? Dil.F("Tezgâhta {0} sipariş poşeti kuryesini bekliyor.", z.hazir) :
                            z.hazirlaniyor > 0 ? Dil.L("Kasiyer siparişi raflardan topluyor.") : Dil.L("Kasiyer müşterilere bakıyor."));
                    BakkalSus(y, BakkalCanli.SusKasa2, Dil.L("İkinci kasa"));
                    break;
                case BakkalCanli.Nesne.Sogutucu:
                    y.Kucuk(Dil.L("Üç içecek soğutucusu ve dondurma dolabı."));
                    BakkalSus(y, BakkalCanli.SusSogutucu, Dil.L("Yeni soğutucu dolap"));
                    break;
                default:
                    y.Kucuk(Dil.L("Sokağa bakan iki vitrin: ekmek ve meyve teşhiri."));
                    BakkalSus(y, BakkalCanli.SusVitrin, Dil.L("Vitrin yenileme"));
                    break;
            }
        }

        /// <summary>Kozmetik süs düğmesi (ücretsiz, yalnız görsel).</summary>
        void BakkalSus(Yazici y, int sus, string ad)
        {
            bool var_ = BakkalCanli.Sus(sus);
            y.Dugme(var_ ? ad + Dil.L(": kaldır") : ad + Dil.L(": ekle (görsel)"), () => BakkalCanli.SusDegistir(sus), true, "kucuk-dg");
        }
    }
}
