using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Canlı atölye binasının (World/DukkanCanli) bina kartındaki bölümü (UI Toolkit; UiBinaKarti çağırır): canlı pencere
    /// (ikinci kamera), açık / kapalı durumu, içerideki insanlar, dükkânsa bugünkü siparişler (gerçek veri), "İçeri gir"
    /// kamerası ve bakış noktaları. Ayrıca kamera bir binanın içindeyken ekranın üstünde duran "Dışarı çık" düğmesi
    /// (mahalle bakkalı için de geçerli).
    /// </summary>
    public partial class GameUI
    {
        Button iceriCikDugme;

        /// <summary>
        /// Kamera içerideyken ekranın üst ortasında "Dışarı çık" düğmesi. Karttaki (havuzlanan) düğmeden bağımsızdır ve
        /// basıldığı anda (PointerDown) çalışır: kart o sırada yeniden çizilse de tıklama kaybolmaz.
        /// </summary>
        void UiIceriCikYenile()
        {
            bool gor = IceriBakis.Acik;
            if (iceriCikDugme == null)
            {
                if (!gor || katUst == null) return;
                iceriCikDugme = U.Dugme(katUst, Dil.L("Dışarı çık (Esc)"), null, "dg-iceri-cik");
                iceriCikDugme.style.position = Position.Absolute;
                iceriCikDugme.style.top = TopBar + 14f;
                iceriCikDugme.style.left = new Length(50f, LengthUnit.Percent);
                iceriCikDugme.style.marginLeft = -70f;
                iceriCikDugme.style.width = 140f;
                iceriCikDugme.style.height = 34f;
                U.Zemin(iceriCikDugme, UITheme.Accent);
                U.Renk(iceriCikDugme, UITheme.AccentText);
                iceriCikDugme.RegisterCallback<PointerDownEvent>(e =>
                {
                    IceriBakis.Cik();
                    binaKirli = true;
                    e.StopPropagation();
                }, TrickleDown.TrickleDown);
            }
            U.Goster(iceriCikDugme, gor);
        }

        /// <summary>Bina kartına canlı bina bölümünü yazar. Kamera bu binanın içindeyse true (kartın kalanı yazılmaz).</summary>
        bool DukkanKarti(Yazici y, DukkanCanli b)
        {
            if (b == null || b.Plan == null) return false;
            var z = b.OzetAl();
            bool iceride = DukkanCanli.Iceride == b;
            var p = b.Plan;

            y.Bolum(Dil.L("Binanın içi") + (string.IsNullOrEmpty(p.etiket) ? "" : " · " + p.etiket));
            var doku = iceride ? null : b.PencereDoku();
            var resim = y.Ozel("dukkan-pencere", () =>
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

            bool konut = p.turGrup == "Konut";
            y.KutularBasla();
            if (z.siparis)
            {
                y.Kutu(Dil.L("Bugün"), Dil.F("{0} sipariş", z.bugun), Dil.F("{0} teslim · {1} yolda", z.teslim, z.yolda));
                y.Kutu(Dil.L("Bugünkü kazanç"), Ft(z.kazanc), Dil.L("teslim edilenlerden"));
                y.Kutu(Dil.L("Tezgâh"), z.hazir > 0 ? Dil.F("{0} poşet hazır", z.hazir) : Dil.L("boş"), z.hazirlaniyor > 0 ? Dil.F("{0} hazırlanıyor", z.hazirlaniyor) : Dil.L("hazırlanan yok"),
                       z.hazir > 0 ? U.Iyi : (Color?)null);
            }
            else y.Kutu(Dil.L("Durum"), konut ? Dil.L("Ev") : z.acik ? Dil.L("Açık") : Dil.L("Kapalı"), konut ? Dil.L("ışıklar akşam yanar") : z.acik ? Dil.L("ışıklar yanıyor") : Dil.L("ışıklar sönük"));
            y.Kutu(Dil.L("İçeride"), z.simule ? $"{z.musteri} {(konut ? Dil.L("kişi") : Dil.L("ziyaretçi"))}" : "—",
                   z.simule ? (z.calisan > 0 ? Dil.F("{0} çalışan", z.calisan) : z.acik ? Dil.L("şu an") : Dil.L("kapalı")) : Dil.L("yaklaşınca görünür"));
            y.KutularBitir();
            if (!z.acik && !konut) y.Kucuk(p.siparis ? Dil.L("Kapalı: kepenkler inik, vitrin karanlık.") : Dil.L("Kapalı: içeride kimse yok, ışıklar sönük."));

            if (iceride)
            {
                y.Kucuk(Dil.L("İçeridesin: fareyle sürükle ya da ok tuşlarıyla etrafa bak, Tab ile yer değiştir, Esc ile çık."));
                for (int i = 0; i < b.BakisSayisi; i++)
                {
                    int no = i;
                    y.Dugme(Dil.L("Bakış: ") + b.BakisAdi(i), () => b.BakisSec(no), b.Bakis != i, "kucuk-dg");
                }
                y.Dugme(Dil.L("Dışarı çık"), () => IceriBakis.Cik(), true, "vurgu");
                return true;
            }
            y.Dugme(Dil.L("İçeri gir"), () => b.IceriGir(), true, "vurgu");
            return false;
        }
    }
}
