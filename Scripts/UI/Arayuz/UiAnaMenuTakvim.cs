using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Ana menü garajındaki duvar takvimi (beyaz tahtanın sağında). Render'da sayfa BOŞ çizilir; arayüz gerçek tarihi yazar
    /// (GameUI.AmgTakvim*). a sol üst, b sağ üst, c sağ alt, d sol alt: sayfanın resimdeki köşeleri (0–1; x genişliğe, y
    /// yüksekliğe göre). oran: sayfanın eni / boyu (metre). gorsel / baslik / izgara: sayfanın içindeki bölgeler (sayfaya göre
    /// 0–1; y üstten): ayın resmi, ay ve yıl satırı, gün adları + gün ızgarası. r, g, b: kâğıdın ışığı (garaj loş: yazılar ve
    /// resim bununla çarpılır). Eski garaj_yerlesim.json'da yok (geçersiz: takvim çizilmez; o render'da takvim resmin içindedir).
    /// </summary>
    [Serializable]
    public class AmgTakvim
    {
        public float ax, ay, bx, by, cx, cy, dx, dy;
        public float oran = 0.714f;
        public AmgAlan gorsel, baslik, izgara;
        public float r = 1f, g = 1f, b = 1f;
        public bool Gecerli => izgara != null && izgara.Gecerli && oran > 0.05f
                               && (Mathf.Abs(bx - ax) + Mathf.Abs(by - ay)) > 1e-4f && (Mathf.Abs(dx - ax) + Mathf.Abs(dy - ay)) > 1e-4f;
    }

    /// <summary>
    /// Garajdaki duvar takvimi: Kayıtlı oyunlar sahnesindeki takvimle (UiKayitlarYazi.cs > KyzTakvimCiz) aynı mantık, ama kamera
    /// duvara yan baktığı için sayfa resimde paralelkenardır: çizim sabit tasarım boyunda (AmgTakvimTasarimG px en) bir kutuya
    /// yapılır ve kutu sayfanın resimdeki paralelkenarına oturtulur (KsEgikYerles: dış döndür · orta ölçekle · iç döndür).
    ///  • Üstte ayın resmi (Resources/UI/Takvim/ay_01 … ay_12.png: on iki illüstrasyonluk TEK SET, Kayıtlar sahnesindeki takvim
    ///    de aynısını kullanır; Tools/Takvim/takvim_aylari.py üretir; dosya yoksa render'daki
    ///    soluk baskı görünür).
    ///  • Ay ve yıl (GameClock.MonthNameOf: dile göre), gün adları (dile göre), haftanın ilk günü dilin kültüründen (Türkçe ve
    ///    Avrupa dillerinde Pazartesi, İngilizce'de Pazar), ay 4–6 hafta satırı.
    ///  • Geçmiş günler kalemle çizili, bugün kırmızı halkalı. Gün değişince (menü açıkken gece yarısı) yeniden çizilir.
    ///  • Önemli günler Kayıtlar sahnesindeki takvimle aynı (ortak: TakvimIsaretleri.cs): ödeme günleri (1: kira, 15: maaş, ay
    ///    sonu: vergi, cuma: fatura noktası) ve tatiller (rakam kırmızı, köşede yıldız). Açıklama satırı burada yok: takvim
    ///    ekranda ~90 px, yazı okunmaz (yalnız kalabalık eder).
    /// Garaj loş: bütün renkler kâğıdın ışığıyla (yerleşimdeki r, g, b) çarpılır (duvar saatinin ibreleri gibi). Çizgi kalınlığı
    /// takvimin ekrandaki ölçeğine göre seçilir (takvim ekranda ~90 px: ince çizgi bir pikselin altına düşüp kaybolmasın).
    /// Durumsuz (static): ana menü (UiAnaMenuGaraj.cs) ve yükleme perdesi (UiYuklemeGaraj.cs) aynı kodu kullanır. Stiller satır
    /// içi (perde ayrı panel; ".yazi" kuralları yazıyı bozmasın); görünümün sabit kısmı AnaMenu.uss "am-takvim-".
    /// </summary>
    public partial class GameUI
    {
        /// <summary>Takvimin öğeleri: dış > orta > iç (KsEgikYerles üçlüsü) > sayfa (W × H tasarım pikseli; çizim bunun içinde).</summary>
        class AmgTakvimEl
        {
            public AmgTakvim a;
            public VisualElement dis, orta, ic, sayfa;
            public float W, H;
            /// <summary>Çizimin yapıldığı gün, dil ve çizgi kalınlığı (değişince yeniden çizilir).</summary>
            public DateTime gun;
            public Dil.Tur dil;
            public float cizgi = 2f, cizilenCizgi = -1f;
            /// <summary>u314: sahnenin ışık tonu (AmgTonla). Ana menü akşam / gece yamasında yazar (AmgKatmanTonGuncelle): takvimin
            /// kırmızıları (pazar, tatil, bugünün halkası) ve ayın resmi gündüz parlaklığında kalmasın.</summary>
            public Vector4 ton = Vector4.one;
        }

        /// <summary>Sayfanın tasarım eni (px); boyu orandan. Ekrandaki boyuna KsEgikYerles ölçekler.</summary>
        const float AmgTakvimTasarimG = 300f;

        static readonly Dictionary<int, Texture2D> amgTakvimDoku = new Dictionary<int, Texture2D>();

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void AmgTakvimOyunBasi() { amgTakvimDoku.Clear(); }

        /// <summary>Ayın üst resmi (Resources/UI/Takvim/ay_NN.png; 1–12). Yoksa null (render'daki baskı görünür).</summary>
        static Texture2D AmgTakvimAyDokusu(int ay)
        {
            ay = Mathf.Clamp(ay, 1, 12);
            if (amgTakvimDoku.TryGetValue(ay, out var t)) return t;
            t = Resources.Load<Texture2D>("UI/Takvim/ay_" + ay.ToString("00"));   // dil:yok
            amgTakvimDoku[ay] = t;
            return t;
        }

        /// <summary>Takvimi kurar (tuvalde; yeri AmgTakvimYerles'te). Yerleşimde takvim yoksa (eski render) null.</summary>
        static AmgTakvimEl AmgTakvimKur(VisualElement tuval, AmgTakvim a)
        {
            if (tuval == null || a == null || !a.Gecerli) return null;
            var k = new AmgTakvimEl { a = a, dis = U.Gecirgen(tuval, "am-garaj-arma") };
            k.orta = U.Gecirgen(k.dis, "am-garaj-arma-orta");
            k.ic = U.Gecirgen(k.orta, "am-garaj-arma-ic");
            k.W = AmgTakvimTasarimG;
            k.H = AmgTakvimTasarimG / Mathf.Max(0.05f, a.oran);
            k.sayfa = U.Gecirgen(k.ic, "am-takvim-sayfa");
            k.sayfa.style.position = Position.Absolute;
            k.sayfa.style.left = 0f;
            k.sayfa.style.top = 0f;
            k.sayfa.style.width = k.W;
            k.sayfa.style.height = k.H;
            k.dis.style.display = DisplayStyle.None;   // yeri belli olana kadar
            return k;
        }

        /// <summary>
        /// Sayfayı resimdeki paralelkenarına oturtur (dg, dy: tuvalin boyu, px) ve çizgi kalınlığını ekrandaki ölçeğe göre seçer.
        /// Yatay kenar üst ve alt kenarın, dikey kenar sol ve sağ kenarın ortalaması (duvar kameraya az yan: dörtgen paralelkenara
        /// çok yakın).
        /// </summary>
        static void AmgTakvimYerles(AmgTakvimEl k, float dg, float dy)
        {
            if (k == null || dg < 1f || dy < 1f) return;
            var a = k.a;
            float ax = a.ax * dg, ay = a.ay * dy, bx = a.bx * dg, by = a.by * dy, cx = a.cx * dg, cy = a.cy * dy, dx = a.dx * dg, dyy = a.dy * dy;
            float ux = ((bx - ax) + (cx - dx)) * 0.5f, uy = ((by - ay) + (cy - dyy)) * 0.5f;
            float vx = ((dx - ax) + (cx - bx)) * 0.5f, vy = ((dyy - ay) + (cy - by)) * 0.5f;
            KsEgikYerles(k.dis, k.orta, k.ic, (ax + bx + cx + dx) * 0.25f, (ay + by + cy + dyy) * 0.25f, k.W, k.H, ux, uy, vx, vy);
            float olcek = Mathf.Max(0.02f, Mathf.Sqrt(ux * ux + uy * uy) / k.W);
            k.cizgi = Mathf.Clamp(0.85f / olcek, 1.2f, 6f);   // ekranda ~0,85 px
            k.dis.style.display = DisplayStyle.Flex;
            AmgTakvimGunKontrol(k);
        }

        /// <summary>Her kare çağrılabilir: gün, dil ya da çizgi kalınlığı (ekran boyu) değiştiyse takvimi yeniden çizer.</summary>
        static void AmgTakvimGunKontrol(AmgTakvimEl k)
        {
            if (k == null) return;
            if (k.sayfa.childCount > 0 && DateTime.Now.Date == k.gun && Dil.Aktif == k.dil && Mathf.Abs(k.cizgi - k.cizilenCizgi) < 0.25f) return;
            AmgTakvimCiz(k);
        }

        /// <summary>Tasarım pikseliyle konan, satır içi stilli yazı (ortalı, tek satır).</summary>
        static Label AmgTakvimYazi(VisualElement kap, string metin, float x, float y, float g, float yuk, float boy, Color renk, bool kalin)
        {
            var l = U.Yazi(kap, metin, "am-takvim-yazi");
            l.style.position = Position.Absolute;
            l.style.left = x;
            l.style.top = y;
            l.style.width = g;
            l.style.height = yuk;
            l.style.marginLeft = l.style.marginRight = l.style.marginTop = l.style.marginBottom = 0f;
            l.style.paddingLeft = l.style.paddingRight = l.style.paddingTop = l.style.paddingBottom = 0f;
            l.style.whiteSpace = WhiteSpace.NoWrap;
            l.style.unityTextAlign = TextAnchor.MiddleCenter;
            l.style.fontSize = Mathf.Max(1f, boy);
            l.style.color = renk;
            if (kalin) U.Kalinlastir(l);
            return l;
        }

        /// <summary>Çizgi: merkezi (cx, cy), uzunluğu, kalınlığı, eğimi (derece); tasarım pikseli.</summary>
        static VisualElement AmgTakvimCizgi(VisualElement kap, float cx, float cy, float uzunluk, float kalinlik, float aci, Color renk)
        {
            var e = U.Gecirgen(kap, "am-takvim-cizgi");
            e.style.position = Position.Absolute;
            e.style.left = cx - uzunluk * 0.5f;
            e.style.top = cy - kalinlik * 0.5f;
            e.style.width = uzunluk;
            e.style.height = kalinlik;
            e.style.backgroundColor = renk;
            if (Mathf.Abs(aci) > 0.01f) e.style.rotate = new Rotate(new Angle(aci, AngleUnit.Degree));
            return e;
        }

        /// <summary>Metnin g enine tek satır sığacağı yazı boyu (enCok'u aşmaz): çeviri uzunsa küçülür.</summary>
        static float AmgTakvimSigdir(string s, float g, float enCok)
        {
            if (string.IsNullOrEmpty(s)) return enCok;
            int genis = 0;
            foreach (char c in s) if (c >= 0x2E80) genis++;   // Çince / Japonca / Korece: tam kare harf
            float harf = Mathf.Lerp(0.60f, 1.02f, genis / (float)s.Length);
            return Mathf.Min(enCok, g / (s.Length * harf));
        }

        /// <summary>Takvimi bugünün tarihiyle baştan çizer (resim, ay / yıl, gün adları, ızgara, günler, çizikler, bugünün halkası).</summary>
        static void AmgTakvimCiz(AmgTakvimEl k)
        {
            var kap = k.sayfa;
            kap.Clear();
            var a = k.a;
            float W = k.W, H = k.H, kal = k.cizgi;
            var bugun = DateTime.Now;
            k.gun = bugun.Date;
            k.dil = Dil.Aktif;
            k.cizilenCizgi = kal;
            int yil = bugun.Year, ay = bugun.Month, gunSayisi = DateTime.DaysInMonth(yil, ay);
            // kâğıdın ışığı: mürekkep ve resim onunla kararır (garaj loş); alfa değişmez
            float ir = Mathf.Clamp01(a.r), ig = Mathf.Clamp01(a.g), ib = Mathf.Clamp01(a.b);
            var ton = k.ton;
            Color Isik(float kr, float kg, float kb, float alfa) => AmgTonla(new Color(kr * ir, kg * ig, kb * ib, alfa), ton);
            Color murekkep = Isik(0.10f, 0.10f, 0.12f, 0.92f), gri = Isik(0.30f, 0.31f, 0.35f, 0.92f), kirmizi = Isik(0.76f, 0.15f, 0.12f, 0.92f);
            Color baski = Isik(0.74f, 0.30f, 0.06f, 0.96f), kalem = Isik(0.13f, 0.21f, 0.50f, 0.85f), cizgi = Isik(0.27f, 0.28f, 0.32f, 0.60f);

            // üstte ayın resmi (kırpılarak doldurur: AnaMenu.uss > am-takvim-gorsel); dosya yoksa render'daki baskı kalır
            var gr = a.gorsel;
            var doku = AmgTakvimAyDokusu(ay);
            if (gr != null && gr.Gecerli && doku != null)
            {
                var e = U.Gecirgen(kap, "am-takvim-gorsel");
                e.style.position = Position.Absolute;
                e.style.left = gr.x0 * W;
                e.style.top = gr.y0 * H;
                e.style.width = (gr.x1 - gr.x0) * W;
                e.style.height = (gr.y1 - gr.y0) * H;
                e.style.backgroundImage = new StyleBackground(doku);
                e.style.unityBackgroundImageTintColor = new Color(ir * ton.x, ig * ton.y, ib * ton.z, 1f);
            }

            // başlık: AY YIL (basılı, marka turuncusu)
            var b = a.baslik;
            if (b != null && b.Gecerli)
            {
                float bg = (b.x1 - b.x0) * W, by = (b.y1 - b.y0) * H;
                string baslik = BuyukHarf(GameClock.MonthNameOf(ay)) + " " + yil;   // dil:yok (ayraç)
                AmgTakvimYazi(kap, baslik, b.x0 * W, b.y0 * H, bg, by, Mathf.Min(by * 0.74f, AmgTakvimSigdir(baslik, bg * 0.94f, 64f)), baski, true);
            }

            // ızgara: üstte gün adları satırı (hücrenin 0,8'i), altında hafta satırları
            int haftaBasi = (int)DayOfWeek.Monday;   // Türkçe: Pazartesi (tr-TR kültürü her platformda olmayabilir: sorulmaz)
            if (!Dil.Turkce)
            {
                try { haftaBasi = (int)Dil.Kultur.DateTimeFormat.FirstDayOfWeek; } catch (Exception) { }
            }
            int kayma = (((int)new DateTime(yil, ay, 1).DayOfWeek - haftaBasi) % 7 + 7) % 7;   // ayın 1'inin sütunu
            int hafta = (kayma + gunSayisi + 6) / 7;
            var iz = a.izgara;
            float x0 = iz.x0 * W, y0 = iz.y0 * H, g = (iz.x1 - iz.x0) * W, y = (iz.y1 - iz.y0) * H;
            float sutun = g / 7f, satir = y / (hafta + 0.8f), adY = satir * 0.8f;
            string[] gunAdi = { Dil.L("Paz"), Dil.L("Pzt"), Dil.L("Sal"), Dil.L("Çar"), Dil.L("Per"), Dil.L("Cum"), Dil.L("Cmt") };   // DayOfWeek sırası (Pazar = 0)
            for (int c = 0; c < 7; c++)
            {
                int dow = (haftaBasi + c) % 7;
                AmgTakvimYazi(kap, gunAdi[dow], x0 + c * sutun, y0, sutun, adY, Mathf.Min(adY * 0.66f, AmgTakvimSigdir(gunAdi[dow], sutun * 0.92f, 40f)),
                              dow == 0 ? kirmizi : gri, true);
            }
            for (int r = 0; r <= hafta; r++) AmgTakvimCizgi(kap, x0 + g * 0.5f, y0 + adY + r * satir, g, kal, 0f, cizgi);
            for (int c = 0; c <= 7; c++) AmgTakvimCizgi(kap, x0 + c * sutun, y0 + adY + hafta * satir * 0.5f, kal, hafta * satir, 0f, cizgi);

            float capraz = Mathf.Atan2(satir, sutun) * Mathf.Rad2Deg, kosegen = Mathf.Sqrt(sutun * sutun + satir * satir);
            for (int gun = 1; gun <= gunSayisi; gun++)
            {
                int h = kayma + gun - 1, c = h % 7, r = h / 7, dow = (haftaBasi + c) % 7;
                float hx = x0 + c * sutun, hy = y0 + adY + r * satir, cx = hx + sutun * 0.5f, cy = hy + satir * 0.5f;
                // önemli günler (TakvimIsaretleri.cs; Kayıtlar sahnesindeki takvimle aynı kurallar): tatilde rakam kırmızı, ödeme
                // simgesi sağ altta (rakam biraz sol üste kayar). Takvim ekranda küçük: simgeler biraz büyük çizilir.
                var isaret = TakvimIsaretleri.Gun(yil, ay, gun, Dil.Aktif);
                var kay = TakvimIsaretleri.RakamKaymasi(isaret, sutun, satir);
                AmgTakvimYazi(kap, gun.ToString(), hx + kay.x, hy + kay.y, sutun, satir, Mathf.Min(satir * 0.60f, sutun * 0.56f),
                              dow == 0 || TakvimIsaretleri.TatilMi(isaret) ? kirmizi : murekkep, gun == bugun.Day);
                TakvimIsaretleri.HucreCiz(kap, isaret, gun, hx, hy, sutun, satir, new Color(ir * ton.x, ig * ton.y, ib * ton.z, 1f), 1.2f);
                if (gun < bugun.Day)
                {
                    // geçen gün: kalemle çapraz çizik (her gün biraz farklı: elle çizilmiş)
                    float f = AmgKarma(gun + 11, 7.131f), f2 = AmgKarma(gun + 3, 3.917f);
                    AmgTakvimCizgi(kap, cx + (f - 0.5f) * sutun * 0.06f, cy + (f2 - 0.5f) * satir * 0.06f, kosegen * (0.62f + 0.14f * f), kal * 1.15f,
                                   -capraz + (f2 - 0.5f) * 9f, kalem);
                }
                else if (gun == bugun.Day)
                {
                    // bugün: kırmızı kalemle halka (hafif yamuk)
                    var halka = U.Gecirgen(kap, "am-takvim-bugun");
                    float hg = sutun * 1.02f, hyuk = satir * 0.98f, hk = kal * 1.5f;
                    halka.style.position = Position.Absolute;
                    halka.style.left = cx - hg * 0.5f;
                    halka.style.top = cy - hyuk * 0.5f;
                    halka.style.width = hg;
                    halka.style.height = hyuk;
                    halka.style.borderLeftWidth = halka.style.borderRightWidth = halka.style.borderTopWidth = halka.style.borderBottomWidth = hk;
                    halka.style.borderLeftColor = halka.style.borderRightColor = halka.style.borderTopColor = halka.style.borderBottomColor = kirmizi;
                    var yuvarlak = new Length(50f, LengthUnit.Percent);
                    halka.style.borderTopLeftRadius = halka.style.borderTopRightRadius = halka.style.borderBottomLeftRadius = halka.style.borderBottomRightRadius = yuvarlak;
                    halka.style.rotate = new Rotate(new Angle(-9f, AngleUnit.Degree));
                }
            }
            AmgTakvimToonYazi(kap);   // toon menüdeyse yazılar hemen el yazısı (saniyelik çeviriyi beklerken boyları atlamasın)
        }

        /// <summary>
        /// Takvim yazıları (AmgTakvimYazi; kalınlar Inter SemiBold) toon ekranında sonradan, ekranın saniyelik AmToonYaziUygula'sıyla
        /// Comic Relief'e çevriliyordu: yeniden çizilen takvimde rakamlar bir an Inter, sonra el yazısı görünüp boyları atlıyordu.
        /// Kabın atalarından biri el yazısına çevrilmişse (AmToonYaziUygula kökün yazı tipini Comic Relief yapar) çevirmeyi hemen
        /// yapar; toon değilse (ya da dil kendi yazı tipini istiyorsa) hiçbir şeye dokunmaz.
        /// </summary>
        static void AmgTakvimToonYazi(VisualElement kap)
        {
            var normal = AnaMenuGorselleri.ToonYazi;
            if (kap == null || normal == null) return;
            for (var p = kap.parent; p != null; p = p.parent)
            {
                var f = p.style.unityFontDefinition;
                if (f.keyword == StyleKeyword.Undefined && f.value.font == normal)
                {
                    AmToonYaziUygula(kap);
                    return;
                }
            }
        }

        // ------------------------------------------------------------------ montun göğsündeki yazılar

        /// <summary>Montta şirket adının altındaki küçük sabit satır (özel ad gibi: çevrilmez; yerleşimde yazilar > "mont_alt").</summary>
        const string AmgMontAltMetin = "PARTNER";   // dil:yok
        const string AmgMontAltKod = "mont_alt", AmgMontKod = "mont";   // dil:yok
        /// <summary>u358: askıdaki yol kaskının yanındaki şirket adı (yerleşimde yazilar > "kask"; beyaz, eğik baskı: montun göğsündeki gibi boyanır).</summary>
        const string AmgKaskKod = "kask";   // dil:yok

        /// <summary>u358: bu yazı bölgesi kaskın yanındaki ad mı (eğik yazılır, beyaz boyanır, kask katmanının üstünde durur).</summary>
        static bool AmgKaskMi(KsYazi a) => a != null && a.kod == AmgKaskKod;

        /// <summary>Yerleşimdeki bu yazı bölgesi montun alt satırı mı (şirket adı değil, sabit metin yazılır).</summary>
        static bool AmgMontAltMi(KsYazi a) => a != null && a.kod == AmgMontAltKod;

        /// <summary>
        /// Montun göğsündeki yazılar beyaz baskıdır (şirket adı ve altındaki küçük satır): çantadaki ad gibi ikincil renge değil,
        /// kumaşın ışığıyla çarpılmış beyaza boyanır. Gövde (ana renk) çok açıksa beyaz okunmaz: o zaman koyu antrasit. u358:
        /// kaskın yanındaki ad da (kabuk ana renk; referans fotoğraftaki beyaz eğik logo gibi).
        /// AmgSirketBoya'dan SONRA çağrılır (o, bütün adları ikincil renge boyar).
        /// </summary>
        static void AmgMontYaziBoya(List<KsYaziEl> yazilar, List<KsYaziEl> altYazilar, Color ana) =>
            AmgMontYaziBoya(yazilar, altYazilar, ana, Color.white);

        /// <summary>Aynısı, baskı rengi carpan ile çarpılarak (toon: varyantın ışık tonu; baskının açık / koyu seçimi yine ana renkten).</summary>
        static void AmgMontYaziBoya(List<KsYaziEl> yazilar, List<KsYaziEl> altYazilar, Color ana, Color carpan)
        {
            float parlaklik = 0.299f * ana.r + 0.587f * ana.g + 0.114f * ana.b;
            Color baski = parlaklik > 0.78f ? new Color(0.12f, 0.13f, 0.15f) : new Color(0.97f, 0.97f, 0.95f);
            baski = new Color(baski.r * carpan.r, baski.g * carpan.g, baski.b * carpan.b, 1f);
            if (yazilar != null)
                foreach (var k in yazilar)
                    if (k != null && k.a != null && (k.a.kod == AmgMontKod || k.a.kod == AmgKaskKod))
                        k.yazi.style.color = new Color(baski.r * k.a.r, baski.g * k.a.g, baski.b * k.a.b, 0.94f);
            if (altYazilar != null)
                foreach (var k in altYazilar)
                    k.yazi.style.color = new Color(baski.r * k.a.r, baski.g * k.a.g, baski.b * k.a.b, 0.90f);
        }
    }
}
