using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Ödül duvarındaki yırtmalı takvimde günün yaprağının yazı alanı (Tools/Blender/odul_duvari.py > duvar_takvimi; canli.json >
    /// takvim): dört köşe, sahne.png'de 0–1: a sol üst, b sağ üst, c sağ alt, d sol alt. Yaprak render'da boş.
    /// </summary>
    [Serializable]
    public class OdcTakvimYer
    {
        public float ax, ay, bx, by, cx, cy, dx, dy;
        public bool Gecerli => Mathf.Abs(bx - ax) > 0.002f && Mathf.Abs(dy - ay) > 0.002f;
    }

    /// <summary>
    /// Ödül duvarındaki yırtmalı (günlük) duvar takvimi (UiAlbumCanli.cs'in parçası; "Odc"). Karton arkalık, manzara baskısı, zımba
    /// şeridi ve yaprak destesi render'da; günün yaprağı render'da BOŞ, yazısını arayüz BUGÜNÜN tarihine (bilgisayarın saati) ve
    /// dile göre yazar: üstte AY ve yıl, ortada büyük gün sayısı, altta gün adı; köşede yılın kaçıncı günü olduğu.
    ///  • Ay ve gün adları oyunun dilinden (GameClock.MonthNameOf, GameClock.DayNames). Pazar ve tatil günlerinde sayı ve gün adı
    ///    kırmızı (tatiller ortak kuraldan: TakvimIsaretleri.cs; dile göre ulusal günler). Ödeme günlerinin küçük işaretleri de
    ///    aynı yerden (ayın 1'i kira, 15'i maaş, son günü vergi, cuma fatura noktası): öteki sahnelerdeki takvimlerle tutarlı.
    ///  • Yazı yaprağın resimdeki dörtgenine oturtulur (takvim çivide hafif yamuk: KsEgikYerles). Tasarım kutusu 220 × 196.
    ///  • Mürekkep kâğıdın ışığıyla çarpılır: soldaki sayfanın lambası yanarken daha canlı, sönükken loş. Işık değişince yalnız
    ///    renkler boyanır (OdcTakvimBoya), yaprak yeniden yazılmaz. Alt tuvalde (toon'da filtresiz odcYazi kabında) durur:
    ///    ışık anahtarı kapanınca kâğıtla birlikte kararır.
    ///  • Gece yarısı gün değişince ve dil değişince yeniden yazılır (saniyede bir bakılır).
    ///  • Toon (OdToon.Acik): kartonun üstündeki baskı (render'da göl-dağ manzarası) yerine o AYIN resmi (Resources/UI/Takvim/
    ///    ay_NN.png: ana menü ve Kayıtlar takvimleriyle ortak tek set; aralıkta karlı gece şehri) arayüzde konur. Yeri render'da
    ///    yok: baskının kartondaki dikdörtgeni (odul_resim.py > TAKVIM_RESIM) yaprağın dörtgeninden dışa uzatılarak bulunur
    ///    (aynı düzlem; OdcTakvimResim*). Alt tuvalde: fırça filtresi ve karartma onu da sahne gibi etkiler; kâğıdın ışığıyla
    ///    boyanır. Klasikte yok (render'daki baskı görünür).
    /// canli.json'da "takvim" yoksa (eski render: üstünde gömülü "17" olan takvim) hiçbir şey yazılmaz.
    /// </summary>
    public partial class GameUI
    {
        const float OdcTakvimW = 220f, OdcTakvimH = 196f;

        // Toon: ayın resminin yaprağın dörtgenine göre yeri (u: yaprağın soluna göre, eni birim; v: üst kenarına göre, boyu birim,
        // aşağı +). Tools/Blender/odul_duvari.py > duvar_takvimi (karton 0,30 × 0,46; deste 0,24 × 0,235; yazı alanı x ±0,11,
        // z -0,006 … -0,202) ve odul_resim.py > TAKVIM_RESIM (0,05–0,95 × 0,06–0,56, kartonun eni birim) ile hesaplandı:
        // resim x ±0,1343, z 0,2113 … 0,0618 (kartonun ortasına göre). Biri değişirse bunlar da.
        // kenarlarda ~%1,5 taşar: render'daki göl manzarası ve ince çerçevesi kenardan sızmasın (küçük hizalama payı)
        const float OdcTakvimResimU0 = -0.1290f, OdcTakvimResimU1 = 1.1290f, OdcTakvimResimV0 = -1.1200f, OdcTakvimResimV1 = -0.3343f;
        const float OdcTakvimResimW = 180f, OdcTakvimResimH = 100.2f;   // tasarım kutusu: dörtgenin oranı (0,2768 / 0,1540)

        /// <summary>Yaprağın öğeleri: dış > orta > iç (KsEgikYerles üçlüsü); çizim için içte temizlenip yeniden doldurulan sayfa.</summary>
        class OdcTakvimEl
        {
            public VisualElement dis, orta, ic;
            public DateTime gun = DateTime.MinValue;
            public Dil.Tur dil;
            /// <summary>isik: son boyamadaki kâğıt ışığı (ham; eşik için); ik: boyamada kullanılan çarpan (toon'da kademeli).</summary>
            public float isik = -1f, ik = -1f, kontrol;
            /// <summary>Son yerleşimin tuval boyu (aynıysa yeniden yazılmaz).</summary>
            public float yerDg = -1f, yerDy = -1f;
            /// <summary>Çizimdeki renkli öğeler ve ışıksız (ik = 1) renkleri: ışık değişince yalnız bunlar boyanır, yazı yeniden kurulmaz.</summary>
            public readonly List<OdcTakvimRenkKaydi> boyalar = new List<OdcTakvimRenkKaydi>();
            /// <summary>Toon: kartonun üstündeki ayın resmi (dış > orta > iç; yoksa null) ve gösterdiği ay.</summary>
            public VisualElement rDis, rOrta, rIc;
            public int resimAy;
        }

        /// <summary>Bir öğenin satır içi rengi: tur 0 yazı rengi, 1 zemin rengi, 2 resim tonu (simgeler).</summary>
        struct OdcTakvimRenkKaydi
        {
            public VisualElement e;
            public int tur;
            public Color renk;
        }

        OdcTakvimEl odcTakvim;

        /// <summary>OdcKur'dan: yaprağın yazı kutusu (alt tuvalde). Yeri yoksa kurulmaz.</summary>
        void OdcTakvimKur(OdcYerler y)
        {
            odcTakvim = null;
            if (y == null || y.takvim == null || !y.takvim.Gecerli || odcAlt == null) return;
            var k = new OdcTakvimEl { dis = U.Gecirgen(odcYazi ?? odcAlt, "odc-takvim") };   // toon: filtresiz kapta (rakamlar net)
            k.orta = U.Gecirgen(k.dis, "odc-takvim-orta");
            k.ic = U.Gecirgen(k.orta, "odc-takvim-ic");
            k.dis.style.display = DisplayStyle.None;   // yeri belli olana kadar
            if (OdToon.Acik)
            {
                // ayın resmi: alt tuvalde (sahneyle birlikte filtrelenir ve kararır), yaprağın yazısından önce
                k.rDis = U.Gecirgen(odcAlt, "odc-takvim");
                k.rOrta = U.Gecirgen(k.rDis, "odc-takvim-orta");
                k.rIc = U.Gecirgen(k.rOrta, "odc-takvim-ic");
                k.rIc.style.backgroundSize = new BackgroundSize(BackgroundSizeType.Cover);
                k.rIc.style.backgroundPositionX = new BackgroundPosition(BackgroundPositionKeyword.Center);
                k.rIc.style.backgroundPositionY = new BackgroundPosition(BackgroundPositionKeyword.Center);
                k.rDis.style.display = DisplayStyle.None;
                k.rDis.SendToBack();   // sahnenin hemen üstünde: ağlar, yazı ve öteki katmanlar önünde
            }
            odcTakvim = k;
        }

        /// <summary>Toon: ayın resmini (bugünün ayı) koyar; dosya yoksa resim gizli kalır (render'daki baskı görünür).</summary>
        static void OdcTakvimResimAyi(OdcTakvimEl k, int ay)
        {
            if (k.rIc == null || k.resimAy == ay) return;
            k.resimAy = ay;
            var t = AmgTakvimAyDokusu(ay);
            if (t != null) k.rIc.style.backgroundImage = new StyleBackground(t);
            else k.rIc.style.backgroundImage = StyleKeyword.None;
            k.rIc.style.visibility = t != null ? Visibility.Visible : Visibility.Hidden;
        }

        /// <summary>OdcOlcekle'den: kutuyu yaprağın dörtgenine oturtur (paralelkenar: karşılıklı kenarların ortalaması). Tuval boyu
        /// değişmediyse dönüşüme dokunmaz (aynı değerleri yeniden yazmak yazıyı boşuna yeniden ölçtürür).</summary>
        void OdcTakvimYerles(float dg, float dy)
        {
            var k = odcTakvim;
            if (k == null || odcYer == null || odcYer.takvim == null || dg < 2f || dy < 2f) return;
            if (dg != k.yerDg || dy != k.yerDy)
            {
                k.yerDg = dg;
                k.yerDy = dy;
                var a = odcYer.takvim;
                float ax = a.ax * dg, ay = a.ay * dy, bx = a.bx * dg, by = a.by * dy, cx = a.cx * dg, cy = a.cy * dy, dx = a.dx * dg, dyy = a.dy * dy;
                float ux = ((bx - ax) + (cx - dx)) * 0.5f, uy = ((by - ay) + (cy - dyy)) * 0.5f;
                float vx = ((dx - ax) + (cx - bx)) * 0.5f, vy = ((dyy - ay) + (cy - by)) * 0.5f;
                KsEgikYerles(k.dis, k.orta, k.ic, (ax + bx + cx + dx) * 0.25f, (ay + by + cy + dyy) * 0.25f, OdcTakvimW, OdcTakvimH, ux, uy, vx, vy);
                if (k.rDis != null)
                {
                    // ayın resmi: aynı düzlemde, yaprağın kenar vektörleriyle dışa (yukarı) uzatılmış dörtgen
                    float u0 = OdcTakvimResimU0, u1 = OdcTakvimResimU1, v0 = OdcTakvimResimV0, v1 = OdcTakvimResimV1;
                    float rmx = ax + ux * (u0 + u1) * 0.5f + vx * (v0 + v1) * 0.5f;
                    float rmy = ay + uy * (u0 + u1) * 0.5f + vy * (v0 + v1) * 0.5f;
                    KsEgikYerles(k.rDis, k.rOrta, k.rIc, rmx, rmy, OdcTakvimResimW, OdcTakvimResimH,
                                 ux * (u1 - u0), uy * (u1 - u0), vx * (v1 - v0), vy * (v1 - v0));
                }
            }
            if (k.dis.style.display != DisplayStyle.Flex) k.dis.style.display = DisplayStyle.Flex;
            if (k.rDis != null && k.rDis.style.display != DisplayStyle.Flex) k.rDis.style.display = DisplayStyle.Flex;
            if (k.ic.childCount == 0) OdcTakvimCiz(k, OdcTakvimIsik());
        }

        /// <summary>Kâğıdın ışığı (0,62 loş … 1 lamba yanıyor): takvim en soldaki panonun yanında, o sayfanın lambası aydınlatır.</summary>
        float OdcTakvimIsik()
        {
            float sev = 0f;
            int enSol = int.MaxValue;
            foreach (var i in odIsiklar)
                if (i.s < enSol) { enSol = i.s; sev = i.seviye; }
            return Mathf.Lerp(0.62f, 1f, Mathf.Clamp01(sev));
        }

        /// <summary>
        /// Seyrek adımda (OdcCanlandir): gün ya da dil değiştiyse (saniyede bir bakılır) yaprağı baştan yazar; kâğıdın ışığı belirgin
        /// değiştiyse (lambanın yanması, kırpışması, anahtar) yalnız renkleri boyar. Eskiden ışık değişince de baştan yazıyordu:
        /// yeni yazılar önce Inter SemiBold kuruluyor, toon'da perdenin saniyelik AmToonYaziUygula'sı onları sonradan Comic Relief'e
        /// çeviriyordu; her yeniden yazımda büyük gün sayısı bir yazı tipinden ötekine atlayıp "büyüyüp küçülüyordu".
        /// </summary>
        void OdcTakvimYaz(float simdi)
        {
            var k = odcTakvim;
            if (k == null || k.dis.style.display == DisplayStyle.None) return;
            if (simdi >= k.kontrol)
            {
                k.kontrol = simdi + 1f;
                if (DateTime.Now.Date != k.gun || Dil.Aktif != k.dil)
                {
                    OdcTakvimCiz(k, OdcTakvimIsik());
                    return;
                }
            }
            float isik = OdcTakvimIsik();
            if (Mathf.Abs(isik - k.isik) > 0.05f || (isik != k.isik && (isik >= 1f || isik <= 0.62f))) OdcTakvimBoya(k, isik);
        }

        /// <summary>Kâğıdın ışığını mürekkebe uygular (renk × ik; alfa aynı). Toon'da ik kademeli (OdToon.Basamak): kademe
        /// değişmedikçe hiçbir öğeye yazılmaz.</summary>
        static void OdcTakvimBoya(OdcTakvimEl k, float isik)
        {
            k.isik = isik;
            float ik = OdToon.Basamak(isik);   // toon denemesinde ışık sert kademeli (UiAlbumToon.cs); kapalıyken aynen
            if (ik == k.ik) return;
            k.ik = ik;
            if (k.rIc != null) k.rIc.style.unityBackgroundImageTintColor = new Color(0.97f * ik, 0.95f * ik, 0.91f * ik, 1f);   // kâğıdın tonu × ışık
            foreach (var b in k.boyalar)
            {
                if (b.e == null) continue;
                var c = new Color(b.renk.r * ik, b.renk.g * ik, b.renk.b * ik, b.renk.a);
                if (b.tur == 0) b.e.style.color = c;
                else if (b.tur == 1) b.e.style.backgroundColor = c;
                else b.e.style.unityBackgroundImageTintColor = c;
            }
        }

        /// <summary>Çizimden sonra: satır içi rengi olan öğeleri ışıksız renkleriyle not eder (OdcTakvimBoya bunları çarpar).</summary>
        static void OdcTakvimBoyalariTopla(OdcTakvimEl k)
        {
            k.boyalar.Clear();
            var kap = k.ic;
            kap.Query<VisualElement>().ForEach(e =>
            {
                if (e == kap) return;
                if (e.style.color.keyword == StyleKeyword.Undefined)
                    k.boyalar.Add(new OdcTakvimRenkKaydi { e = e, tur = 0, renk = e.style.color.value });
                if (e.style.backgroundColor.keyword == StyleKeyword.Undefined)
                    k.boyalar.Add(new OdcTakvimRenkKaydi { e = e, tur = 1, renk = e.style.backgroundColor.value });
                if (e.style.unityBackgroundImageTintColor.keyword == StyleKeyword.Undefined)
                    k.boyalar.Add(new OdcTakvimRenkKaydi { e = e, tur = 2, renk = e.style.unityBackgroundImageTintColor.value });
            });
        }

        /// <summary>Yaprağı bugünün tarihiyle baştan yazar (tasarım kutusu OdcTakvimW × OdcTakvimH): renkler ışıksız (ik = 1)
        /// kurulur, ardından kâğıdın şu anki ışığıyla boyanır. Toon'da yazı tipi hemen el yazısına çevrilir (sonradan değil).</summary>
        static void OdcTakvimCiz(OdcTakvimEl k, float isik)
        {
            var kap = k.ic;
            kap.Clear();
            var bugun = DateTime.Now;
            k.gun = bugun.Date;
            k.dil = Dil.Aktif;
            k.kontrol = Time.unscaledTime + 1f;
            const float W = OdcTakvimW;
            int yil = bugun.Year, ay = bugun.Month, gun = bugun.Day;
            OdcTakvimResimAyi(k, ay);   // toon: kartonun üstündeki ayın resmi (ay değişince)
            var isaret = TakvimIsaretleri.Gun(yil, ay, gun, Dil.Aktif);
            bool kirmiziGun = bugun.DayOfWeek == DayOfWeek.Sunday || TakvimIsaretleri.TatilMi(isaret);
            Color murekkep = new Color(0.15f, 0.15f, 0.17f, 0.94f), kirmizi = new Color(0.74f, 0.15f, 0.11f, 0.95f), gri = new Color(0.34f, 0.33f, 0.33f, 0.85f);
            Color ana = kirmiziGun ? kirmizi : murekkep;

            // üstte ay ve yıl (basılı, harf aralıklı), altında ince çizgi
            string baslik = BuyukHarf(GameClock.MonthNameOf(ay)) + " " + yil;   // dil:yok (ayraç)
            var ayYazi = AmgTakvimYazi(kap, baslik, 6f, 3f, W - 12f, 28f, Mathf.Min(19f, AmgTakvimSigdir(baslik, (W - 30f) * 0.92f, 19f)), murekkep, true);
            ayYazi.style.letterSpacing = 1.2f;
            AmgTakvimCizgi(kap, W * 0.5f, 33.5f, W * 0.80f, 1.3f, 0f, gri);

            // ortada büyük gün sayısı
            var sayi = AmgTakvimYazi(kap, gun.ToString(), 0f, 30f, W, 122f, 116f, ana, true);   // dil:yok (rakam)
            sayi.style.letterSpacing = -2f;

            // altta gün adı (GameClock.DayNames: Pazartesi = 0), üstünde ince çizgi
            AmgTakvimCizgi(kap, W * 0.5f, 153.5f, W * 0.80f, 1.3f, 0f, gri);
            string gunAdi = BuyukHarf(GameClock.DayNames[((int)bugun.DayOfWeek + 6) % 7]);
            var gunYazi = AmgTakvimYazi(kap, gunAdi, 30f, 156f, W - 60f, 32f, Mathf.Min(21f, AmgTakvimSigdir(gunAdi, (W - 70f) * 0.90f, 21f)), ana, true);
            gunYazi.style.letterSpacing = 1f;

            // sol altta yılın kaçıncı günü (yırtmalı takvimlerdeki küçük sayı)
            AmgTakvimYazi(kap, bugun.DayOfYear.ToString(), 4f, 168f, 30f, 18f, 11f, gri, false);   // dil:yok (rakam)

            // önemli günler (öteki takvimlerle aynı kurallar): tatil yıldızı sayının sağ üstünde, ödeme simgesi / fatura noktası sağ altında
            TakvimIsaretleri.HucreCiz(kap, isaret & TakvimIsaret.Tatil, gun, 178f, 40f, 34f, 34f, Color.white, 1.5f);
            TakvimIsaretleri.HucreCiz(kap, isaret & ~TakvimIsaret.Tatil, gun, 160f, 98f, 54f, 50f, Color.white, 1.2f);

            AmgTakvimToonYazi(kap);   // toon perdesindeyse yazılar şimdi el yazısı (saniyelik çeviriyi beklemez: atlama olmasın)
            OdcTakvimBoyalariTopla(k);
            k.ik = -1f;   // yeni öğeler: boyama kesin yazsın
            OdcTakvimBoya(k, isik);
        }
    }
}
