using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Ana menü garajında arayüzün yazdığı düz bir bölge (garaj_yerlesim.json > ekranlar; ana_menu_garaj.py > ae_ekranlar):
    /// kod "lcd" (güç istasyonunun ekranı), "sayac" (sigorta panosundaki sayacın ekranı), "tahta_sol" / "tahta_sag" (beyaz
    /// tahtadaki iki başlık; render'da boş). a sol üst, b sağ üst, c sağ alt, d sol alt: bölgenin resimdeki köşeleri (0–1; x
    /// genişliğe, y yüksekliğe göre). oran: eni / boyu (metre). r, g, b: yüzeyin ışığı (tahta loş: yazı bununla çarpılır;
    /// ışıklı ekranlarda 1). Eski garaj_yerlesim.json'da yok (o render'da bu eşyalar yok: hiçbir şey çizilmez).
    /// </summary>
    [Serializable]
    public class AmgEkran
    {
        public string kod;
        public float ax, ay, bx, by, cx, cy, dx, dy;
        public float oran = 1f;
        public float r = 1f, g = 1f, b = 1f;
        public bool Gecerli => !string.IsNullOrEmpty(kod) && oran > 0.05f
                               && (Mathf.Abs(bx - ax) + Mathf.Abs(by - ay)) > 1e-4f && (Mathf.Abs(dx - ax) + Mathf.Abs(dy - ay)) > 1e-4f;
    }

    /// <summary>
    /// Odadaki küçük bir ışığın yeri (garaj_yerlesim.json > isiklar; ana_menu_garaj.py > ae_isiklar): x, y, z metre (betiğin
    /// dünya koordinatı; arayüz sahnenin kamerasıyla resme düşürür), en / boy parıltının boyu (metre). kod: "aku" (e-bisiklet
    /// aküsünün yanıp sönen gösterge ışığı), "sarj", "istasyon", "lcd", "priz", "sayac". Parıltılar UiAnaMenuCanli.cs'te.
    /// </summary>
    [Serializable]
    public class AmgIsikNokta { public string kod; public float x, y, z, en, boy; }

    /// <summary>
    /// Ana menü garajının sol-arka köşesindeki eşyaların canlı / çevirili yazıları (ayrıntı turu 2). Render'da bu yerler BOŞ
    /// çizilir (Tools/Blender/ana_menu_garaj.py); arayüz üstüne yazar:
    ///  • Güç istasyonunun LCD'si: şarj yüzdesi (oturum boyunca gerçek zamanla ağır ağır dolar: AnaMenuDetay, UiAnaMenuDetay.cs),
    ///    beş hücreli doluluk çubuğu (sıradaki hücre yanıp söner: şarj oluyor; %100'de hepsi sabit) ve giriş gücü (W; dolunca 0).
    ///  • Sigorta panosundaki sayaç: kWh (gerçek saatle ilerler; ~40 sn'de bir son hane artar). Darbe ışığı UiAnaMenuCanli.cs'te.
    ///  • Beyaz tahtadaki iki başlık (oyunun diliyle; tahtanın geri kalanı dilsiz işaretler: saat, kutucuk, rota).
    /// Her bölge resimde bir paralelkenar: çizim sabit tasarım boyunda bir kutuya yapılır, kutu bölgeye oturtulur (KsEgikYerles;
    /// duvar takvimi gibi: UiAnaMenuTakvim.cs). Stiller satır içi; sınıflar takvimin sabit sınıfları (AnaMenu.uss "am-takvim-").
    /// UiAnaMenuGaraj.cs çağırır: AmeKur (AmgKur), AmeYerles (AmgOlcekle), AmeCanlandir (AmgCanlandir), AmeSifirla (AmgSifirla).
    /// Durumsuz (static; durum AmeDurum'da): yükleme perdesi (UiYuklemeGaraj.cs) aynı kodu kullanır (orada değerler durağan).
    /// </summary>
    public partial class GameUI
    {
        const string AmeLcdKod = "lcd", AmeSayacKod = "sayac", AmeTahtaSolKod = "tahta_sol", AmeTahtaSagKod = "tahta_sag";   // dil:yok

        /// <summary>Bir bölgenin öğeleri: dış > orta > iç (KsEgikYerles üçlüsü) > sayfa (W × H tasarım pikseli).</summary>
        class AmeEkranEl
        {
            public AmgEkran a;
            public VisualElement dis, orta, ic, sayfa;
            public float W, H;
            public Label yazi, altYazi;
            public VisualElement[] hucre;
            /// <summary>u314: sahnenin ışık tonu (AmgTonla; x y z oran, w doygunluk). Ana menü akşam / gece yamasında yazar
            /// (AmgKatmanTonGuncelle); tahtadaki kırmızı ve mavi kalem gündüz parlaklığında kalmasın.</summary>
            public Vector4 ton = Vector4.one;
        }

        /// <summary>Kurulmuş ekranlar ve en son yazılan değerler (değişince yazılır). Ana menü ve yükleme perdesi ayrı tutar.</summary>
        class AmeDurum
        {
            public readonly List<AmeEkranEl> ekranlar = new List<AmeEkranEl>();
            public AmeEkranEl lcd, sayac;
            public Dil.Tur dil;
            public int yuzde = -1, watt = -1, hucre = -1;
            public long sayacDeger = -1;
        }

        /// <summary>Ana menüdeki ekranlar (AmgKur kurar; yoksa null).</summary>
        AmeDurum ameDurum;

        static readonly Color AmeLcdRenk = new Color(0.62f, 0.95f, 1f, 0.95f), AmeLcdSonuk = new Color(0.62f, 0.95f, 1f, 0.16f);
        static readonly Color AmeSayacRenk = new Color(1f, 0.42f, 0.16f, 0.95f);

        /// <summary>
        /// Yerleşimdeki ekranları kurar (tuvalde; yerleri AmeYerles'te). Eski render'da (ekranlar yok) null. Durumsuz (static):
        /// ana menü (AmgKur, takvimden sonra) ve yükleme perdesi (UiYuklemeGaraj.cs; orada değerler kurulduğu andaki hâliyle durur).
        /// </summary>
        static AmeDurum AmeKur(VisualElement tuval, AnaMenuGarajYerlesim yer)
        {
            if (tuval == null || yer == null || yer.ekranlar == null || yer.ekranlar.Length == 0) return null;
            var d = new AmeDurum();
            foreach (var a in yer.ekranlar)
            {
                if (a == null || !a.Gecerli) continue;
                bool lcd = a.kod == AmeLcdKod, sayac = a.kod == AmeSayacKod, tahta = a.kod == AmeTahtaSolKod || a.kod == AmeTahtaSagKod;
                if (!lcd && !sayac && !tahta) continue;
                var k = new AmeEkranEl { a = a, dis = U.Gecirgen(tuval, "am-garaj-arma") };
                k.orta = U.Gecirgen(k.dis, "am-garaj-arma-orta");
                k.ic = U.Gecirgen(k.orta, "am-garaj-arma-ic");
                k.W = tahta ? 300f : 220f;
                k.H = k.W / Mathf.Max(0.05f, a.oran);
                k.sayfa = U.Gecirgen(k.ic, "am-takvim-sayfa");
                k.sayfa.style.position = Position.Absolute;
                k.sayfa.style.left = 0f;
                k.sayfa.style.top = 0f;
                k.sayfa.style.width = k.W;
                k.sayfa.style.height = k.H;
                k.dis.style.display = DisplayStyle.None;   // yeri belli olana kadar
                if (lcd) { AmeLcdKur(k); d.lcd = k; }
                else if (sayac) { AmeSayacKur(k); d.sayac = k; }
                else AmeBaslikYaz(k);
                d.ekranlar.Add(k);
            }
            if (d.ekranlar.Count == 0) return null;
            d.dil = Dil.Aktif;
            AmeDegerYaz(d, Time.unscaledTime);
            return d;
        }

        /// <summary>LCD: solda büyük yüzde, sağda beş hücreli doluluk çubuğu, altında giriş gücü.</summary>
        static void AmeLcdKur(AmeEkranEl k)
        {
            float W = k.W, H = k.H;
            k.yazi = AmgTakvimYazi(k.sayfa, "", W * 0.02f, H * 0.04f, W * 0.60f, H * 0.92f, H * 0.56f, AmeLcdRenk, true);
            k.hucre = new VisualElement[5];
            float x0 = W * 0.64f, g = W * 0.32f, ara = g * 0.05f, hg = (g - 4f * ara) / 5f, hy = H * 0.34f;
            for (int i = 0; i < 5; i++)
                k.hucre[i] = AmgTakvimCizgi(k.sayfa, x0 + i * (hg + ara) + hg * 0.5f, H * 0.33f, hg, hy, 0f, AmeLcdRenk);
            k.altYazi = AmgTakvimYazi(k.sayfa, "", x0, H * 0.56f, g, H * 0.38f, H * 0.30f, AmeLcdRenk, false);
        }

        /// <summary>Sayaç: kırmızı-turuncu rakamlar (kWh) ve sağda küçük birim.</summary>
        static void AmeSayacKur(AmeEkranEl k)
        {
            float W = k.W, H = k.H;
            k.yazi = AmgTakvimYazi(k.sayfa, "", W * 0.03f, 0f, W * 0.74f, H, H * 0.64f, AmeSayacRenk, true);
            k.yazi.style.letterSpacing = 2f;
            k.altYazi = AmgTakvimYazi(k.sayfa, "kWh", W * 0.77f, H * 0.34f, W * 0.22f, H * 0.56f, H * 0.34f, AmeSayacRenk, false);   // dil:yok (birim)
        }

        /// <summary>Tahtadaki başlık: tahta kalemiyle yazılmış gibi (sola dayalı, hafif eğik), tahtanın ışığıyla kararır.</summary>
        static void AmeBaslikYaz(AmeEkranEl k)
        {
            bool sol = k.a.kod == AmeTahtaSolKod;
            string metin = BuyukHarf(sol ? Dil.L("Bugün") : Dil.L("Rota"));
            float ir = Mathf.Clamp01(k.a.r), ig = Mathf.Clamp01(k.a.g), ib = Mathf.Clamp01(k.a.b);
            // sol başlık mavi, sağ başlık kırmızı kalem (altlarındaki render'daki çizgilerle aynı renkler)
            Color renk = sol ? new Color(0.12f * ir, 0.31f * ig, 0.63f * ib, 0.92f) : new Color(0.70f * ir, 0.15f * ig, 0.12f * ib, 0.92f);
            renk = AmgTonla(renk, k.ton);   // u314: akşam / gece sahnenin ışığıyla kararır ve solar
            float boy = Mathf.Min(k.H * 0.84f, AmgTakvimSigdir(metin, k.W * 0.94f, 80f));
            if (k.yazi == null)
            {
                k.yazi = AmgTakvimYazi(k.sayfa, metin, k.W * 0.01f, 0f, k.W * 0.98f, k.H, boy, renk, true);
                k.yazi.style.unityTextAlign = TextAnchor.MiddleLeft;
                k.yazi.style.rotate = new Rotate(new Angle(sol ? -1.2f : 0.8f, AngleUnit.Degree));
            }
            else
            {
                k.yazi.text = metin;
                k.yazi.style.fontSize = Mathf.Max(1f, boy);
                k.yazi.style.color = renk;
            }
        }

        /// <summary>AmgOlcekle'den: her bölgeyi resimdeki paralelkenarına oturtur (dg, dy: tuvalin boyu, px).</summary>
        static void AmeYerles(AmeDurum d, float dg, float dy)
        {
            if (d == null || dg < 1f || dy < 1f) return;
            foreach (var k in d.ekranlar)
            {
                var a = k.a;
                float ax = a.ax * dg, ay = a.ay * dy, bx = a.bx * dg, by = a.by * dy, cx = a.cx * dg, cy = a.cy * dy, dx = a.dx * dg, dyy = a.dy * dy;
                float ux = ((bx - ax) + (cx - dx)) * 0.5f, uy = ((by - ay) + (cy - dyy)) * 0.5f;
                float vx = ((dx - ax) + (cx - bx)) * 0.5f, vy = ((dyy - ay) + (cy - by)) * 0.5f;
                KsEgikYerles(k.dis, k.orta, k.ic, (ax + bx + cx + dx) * 0.25f, (ay + by + cy + dyy) * 0.25f, k.W, k.H, ux, uy, vx, vy);
                k.dis.style.display = DisplayStyle.Flex;
            }
        }

        /// <summary>AmgCanlandir'dan (her kare): dil değiştiyse başlıklar; yüzde, hücreler, güç ve sayaç değişince yazılır.</summary>
        static void AmeCanlandir(AmeDurum d, float simdi)
        {
            if (d == null) return;
            if (Dil.Aktif != d.dil)
            {
                d.dil = Dil.Aktif;
                d.yuzde = -1;   // "%87" / "87%" dile göre
                foreach (var k in d.ekranlar)
                    if (k != d.lcd && k != d.sayac) AmeBaslikYaz(k);
            }
            AmeDegerYaz(d, simdi);
        }

        /// <summary>LCD'nin değerleri oturumun şarj durumundan (AnaMenuDetay), sayacınki gerçek saatten (menü her açılışta kaldığı yerden sürer).</summary>
        static void AmeDegerYaz(AmeDurum d, float simdi)
        {
            var an = DateTime.Now;
            if (d.lcd != null)
            {
                // şarj oturum boyunca gerçek zamanla ağır ağır dolar (AnaMenuDetay; UiAnaMenuDetay.cs): birkaç dakikada %1
                int yuzde = Mathf.Clamp(Mathf.FloorToInt(AnaMenuDetay.SarjYuzde), 0, 100);
                if (yuzde != d.yuzde)
                {
                    d.yuzde = yuzde;
                    U.Metin(d.lcd.yazi, "%" + yuzde);
                }
                // hücreler: dolu olanlar yanık, sıradaki 0,6 sn aralıkla yanıp söner; %100'de hepsi sabit yanar (şarj bitti)
                int dolu = yuzde / 20, durum = dolu * 2 + (yuzde < 100 && Mathf.Repeat(simdi, 1.2f) < 0.6f ? 1 : 0);
                if (durum != d.hucre)
                {
                    d.hucre = durum;
                    for (int i = 0; i < d.lcd.hucre.Length; i++)
                        d.lcd.hucre[i].style.backgroundColor = i < dolu || (i == dolu && (durum & 1) == 1) ? AmeLcdRenk : AmeLcdSonuk;
                }
                // giriş gücü: dolmaya yakın düşer, dolunca birkaç saniyede 0 W
                int watt = AnaMenuDetay.SarjWatt(simdi);
                if (watt != d.watt)
                {
                    d.watt = watt;
                    d.lcd.altYazi.text = watt + "W";   // dil:yok (birim)
                }
            }
            if (d.sayac != null)
            {
                // yüzde bir kWh: yılın günü ve günün saatiyle ilerler (~0,9 kW çekiş)
                long deger = (long)((4200.0 + an.DayOfYear * 6.4 + an.TimeOfDay.TotalHours * 0.9) * 100.0);
                if (deger != d.sayacDeger)
                {
                    d.sayacDeger = deger;
                    var ik = System.Globalization.CultureInfo.InvariantCulture;
                    d.sayac.yazi.text = (deger / 100).ToString("00000", ik) + "." + (deger % 100).ToString("00", ik);   // dil:yok
                }
            }
        }

        /// <summary>AmgSifirla'dan: öğeler ekranla birlikte gitti.</summary>
        void AmeSifirla() { ameDurum = null; }
    }
}
