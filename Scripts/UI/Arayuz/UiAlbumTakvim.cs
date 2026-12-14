using System;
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
    ///  • Mürekkep kâğıdın ışığıyla çarpılır: soldaki sayfanın lambası yanarken daha canlı, sönükken loş. Alt tuvalde durur
    ///    (karartmanın altında): ışık anahtarı kapanınca kâğıtla birlikte kararır.
    ///  • Gece yarısı gün değişince ve dil değişince yeniden yazılır (saniyede bir bakılır).
    /// canli.json'da "takvim" yoksa (eski render: üstünde gömülü "17" olan takvim) hiçbir şey yazılmaz.
    /// </summary>
    public partial class GameUI
    {
        const float OdcTakvimW = 220f, OdcTakvimH = 196f;

        /// <summary>Yaprağın öğeleri: dış > orta > iç (KsEgikYerles üçlüsü); çizim için içte temizlenip yeniden doldurulan sayfa.</summary>
        class OdcTakvimEl
        {
            public VisualElement dis, orta, ic;
            public DateTime gun = DateTime.MinValue;
            public Dil.Tur dil;
            public float isik = -1f, kontrol;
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
            odcTakvim = k;
        }

        /// <summary>OdcOlcekle'den: kutuyu yaprağın dörtgenine oturtur (paralelkenar: karşılıklı kenarların ortalaması).</summary>
        void OdcTakvimYerles(float dg, float dy)
        {
            var k = odcTakvim;
            if (k == null || odcYer == null || odcYer.takvim == null || dg < 2f || dy < 2f) return;
            var a = odcYer.takvim;
            float ax = a.ax * dg, ay = a.ay * dy, bx = a.bx * dg, by = a.by * dy, cx = a.cx * dg, cy = a.cy * dy, dx = a.dx * dg, dyy = a.dy * dy;
            float ux = ((bx - ax) + (cx - dx)) * 0.5f, uy = ((by - ay) + (cy - dyy)) * 0.5f;
            float vx = ((dx - ax) + (cx - bx)) * 0.5f, vy = ((dyy - ay) + (cy - by)) * 0.5f;
            KsEgikYerles(k.dis, k.orta, k.ic, (ax + bx + cx + dx) * 0.25f, (ay + by + cy + dyy) * 0.25f, OdcTakvimW, OdcTakvimH, ux, uy, vx, vy);
            k.dis.style.display = DisplayStyle.Flex;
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

        /// <summary>Seyrek adımda: gün ya da dil değiştiyse (saniyede bir bakılır) ya da kâğıdın ışığı belirgin değiştiyse yeniden yazar.</summary>
        void OdcTakvimYaz(float simdi)
        {
            var k = odcTakvim;
            if (k == null || k.dis.style.display == DisplayStyle.None) return;
            float isik = OdcTakvimIsik();
            bool yeniden = Mathf.Abs(isik - k.isik) > 0.05f || (isik != k.isik && (isik >= 1f || isik <= 0.62f));
            if (!yeniden && simdi >= k.kontrol)
            {
                k.kontrol = simdi + 1f;
                yeniden = DateTime.Now.Date != k.gun || Dil.Aktif != k.dil;
            }
            if (yeniden) OdcTakvimCiz(k, isik);
        }

        /// <summary>Yaprağı bugünün tarihiyle baştan yazar (tasarım kutusu OdcTakvimW × OdcTakvimH).</summary>
        static void OdcTakvimCiz(OdcTakvimEl k, float isik)
        {
            var kap = k.ic;
            kap.Clear();
            var bugun = DateTime.Now;
            k.gun = bugun.Date;
            k.dil = Dil.Aktif;
            k.isik = isik;
            k.kontrol = Time.unscaledTime + 1f;
            const float W = OdcTakvimW;
            int yil = bugun.Year, ay = bugun.Month, gun = bugun.Day;
            var isaret = TakvimIsaretleri.Gun(yil, ay, gun, Dil.Aktif);
            bool kirmiziGun = bugun.DayOfWeek == DayOfWeek.Sunday || TakvimIsaretleri.TatilMi(isaret);
            float ik = OdToon.Basamak(isik);   // toon denemesinde ışık sert kademeli (UiAlbumToon.cs); kapalıyken aynen
            Color Isik(float kr, float kg, float kb, float alfa) => new Color(kr * ik, kg * ik, kb * ik, alfa);
            Color murekkep = Isik(0.15f, 0.15f, 0.17f, 0.94f), kirmizi = Isik(0.74f, 0.15f, 0.11f, 0.95f), gri = Isik(0.34f, 0.33f, 0.33f, 0.85f);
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
            var kagit = new Color(ik, ik, ik, 1f);
            TakvimIsaretleri.HucreCiz(kap, isaret & TakvimIsaret.Tatil, gun, 178f, 40f, 34f, 34f, kagit, 1.5f);
            TakvimIsaretleri.HucreCiz(kap, isaret & ~TakvimIsaret.Tatil, gun, 160f, 98f, 54f, 50f, kagit, 1.2f);
        }
    }
}
