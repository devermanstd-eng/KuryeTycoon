using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Ana menü garajındaki dört canlı ayrıntının OTURUM durumu ve deneme kancaları (çizim: GameUI > Amd*, aşağıda).
    ///  • Güç istasyonunun şarjı: oturumun başında rastgele bir yüzdeden başlar (%41–67), gerçek zamanla ağır ağır dolar
    ///    (%80'e kadar %1 = 2,5 dk, sonra %1 = 4 dk: dolmaya yakın yavaşlar) ve %100'de durur. Oyun oynanırken de sürer (gerçek
    ///    saat), menüye dönünce kaldığı yerden görünür; oyun kapanınca sıfırlanır (kayda yazılmaz: süs).
    ///  • Deneme (Kurye Tycoon > Deneme: Ana menü ışığı; Editor/AnaMenuIsikDeneme.cs): SarjAyarla, BildirimIste, FarIste.
    /// </summary>
    public static class AnaMenuDetay
    {
        /// <summary>%1'in dolma süresi (sn): eşiğe kadar hızlı, eşikten sonra yavaş.</summary>
        const float SnHizli = 150f, SnYavas = 240f, Esik = 80f;
        static bool basladi;
        static double bas;
        static float ilk;

        /// <summary>Deneme: true yapılınca telefona hemen bildirim düşer / hemen bir araba geçer (gündüz de); arayüz false'a çeker.</summary>
        public static bool BildirimIste, FarIste;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void OyunBasi() { basladi = false; BildirimIste = FarIste = false; }

        static void Basla()
        {
            if (basladi) return;
            basladi = true;
            bas = Time.realtimeSinceStartupAsDouble;
            ilk = 41f + 26f * (float)new System.Random(unchecked((int)DateTime.Now.Ticks)).NextDouble();
        }

        /// <summary>Başlangıç yüzdesinden %100'e kadar geçen süre (sn).</summary>
        static double DolmaSuresi => ilk < Esik ? (Esik - ilk) * SnHizli + (100f - Esik) * SnYavas : (100f - ilk) * SnYavas;

        /// <summary>Şu anki şarj (0–100, kesirli).</summary>
        public static float SarjYuzde
        {
            get
            {
                Basla();
                double e = Math.Max(0.0, Time.realtimeSinceStartupAsDouble - bas);
                double y;
                if (ilk < Esik)
                {
                    double t = (Esik - ilk) * SnHizli;
                    y = e < t ? ilk + e / SnHizli : Esik + (e - t) / SnYavas;
                }
                else y = ilk + e / SnYavas;
                return (float)Math.Min(100.0, y);
            }
        }

        /// <summary>%100'e ulaşalı kaç saniye oldu (dolmadıysa eksi).</summary>
        public static float DoluSure { get { Basla(); return (float)(Time.realtimeSinceStartupAsDouble - bas - DolmaSuresi); } }

        public static bool SarjDolu => DoluSure >= 0f;

        /// <summary>
        /// Giriş gücü (W): %80'e kadar ~95 W (hafif oynar), sonra dolmaya doğru ~24 W'a iner; dolunca birkaç saniyede 0'a düşer.
        /// </summary>
        public static int SarjWatt(float simdi)
        {
            float y = SarjYuzde, d = DoluSure;
            if (d >= 0f) return Mathf.RoundToInt(22f * Mathf.Exp(-d / 4f));
            float oyna = Mathf.PerlinNoise(simdi * 0.15f, 3.1f);
            if (y < Esik) return 92 + Mathf.RoundToInt(6f * oyna);
            return Mathf.RoundToInt(Mathf.Lerp(92f, 24f, (y - Esik) / (100f - Esik)) + 3f * oyna);
        }

        /// <summary>Deneme: şarjı verilen yüzdeye çeker (oradan dolmaya devam eder).</summary>
        public static void SarjAyarla(float yuzde)
        {
            basladi = true;
            ilk = Mathf.Clamp(yuzde, 0f, 100f);
            bas = Time.realtimeSinceStartupAsDouble;
        }
    }

    /// <summary>
    /// Ana menü garajının dört canlı ayrıntısı (render yok; hepsi arayüz). UiAnaMenuGaraj.cs çağırır: AmdKur (AmgKur'un sonunda,
    /// AmcKur'dan sonra), AmdYerles (AmgOlcekle), AmdCanlandir (AmgIsikCanlandir'ın sonunda; her ~33 ms), AmdSifirla (AmgSifirla).
    ///  1) Camda yağmur / kar (AmdCamCizim; Painter2D): kepenk aralığındaki cam yüzeyi (garaj_yerlesim.json > ekranlar > "cam";
    ///     ana_menu_garaj.py > ae_ekranlar). Yağmurda cama küçük boncuklar konar, büyür; ağırlaşan damla tutuk tutuk süzülür,
    ///     yolundaki boncukları ve öbür damlaları yutup hızlanır, arkasında ince bir su izi ve minik kalıntı damlalar bırakır.
    ///     Karda taneler cama yapışır, ağır ağır kayarak erir (bazısı minik bir damla bırakır). Hava açılınca cam kurur
    ///     (boncuklar küçülerek kaybolur); açık havada hiçbir şey çizilmez (öğe gizli).
    ///  2) Masadaki telefon (ekranlar > "telefon": ekranının resimdeki dörtgeni): 20–60 sn'de bir sipariş bildirimi. Ekran
    ///     yanar (masaya hafif ışık vurur), telefon iki kısa titrer, üstünde küçük bir bildirim balonu belirir (restoran adı ve
    ///     tutar; telefon resimde ~45 × 5 piksel, yazı ekranına sığmaz), birkaç saniye sonra balon ve ekran söner.
    ///  3) Güç istasyonunun şarjı: AnaMenuDetay (yukarıda); LCD UiAnaMenuEsya.cs'te, ışıklar UiAnaMenuCanli.cs'te.
    ///  4) Gece (akşam / gece dönemi) 30–90 sn'de bir sokaktan araba geçer: farları kepenk aralığından içeri vurur. Işık lekesi
    ///     gerçek geometriden hesaplanır (iki far, aralığın dört köşesinden geçen ışınlar → zemin ve sağ yan duvar; odanın
    ///     kamerasıyla resme düşürülür), araba ilerledikçe duvarda ve zeminde süzülür; kenarı yumuşak (iç içe soluk katmanlar),
    ///     gücü düşük. Yön rastgele: yakın şerit sağa (+x; leke sağ duvarda kameraya doğru kayar), uzak şerit sola (leke zeminde).
    ///     Aralık alçak (0,9 m) ve farlar ondan aşağıda olduğu için ışık tavana ulaşamaz: duvarın alt ~1,2 m'si ve zemin.
    /// Yerleşimde "cam" / "telefon" yoksa (eski garaj_yerlesim.json) o ayrıntı çizilmez; farlar yerleşimden bağımsızdır.
    /// </summary>
    public partial class GameUI
    {
        const string AmdCamKod = "cam", AmdTelefonKod = "telefon";   // dil:yok

        // ------------------------------------------------------------------ 1) cam (yağmur damlaları, kar taneleri)

        /// <summary>
        /// Camdaki su ve karın benzetimi ve çizimi (Painter2D). Birim: tasarım pikseli (W × H; 1920 enindeki resimde ~1 px).
        /// GameUI her kare yagmur / kar / ruzgar / isik / ton yazar, Ilerle(dt) çağırır; Aktif değilken öğe gizlenir.
        /// </summary>
        class AmdCamCizim : VisualElement
        {
            public readonly float W, H;
            /// <summary>Yağmur (0; 0,6 yağmur; 1 fırtına), kar (0–1), rüzgâr (0–1), dışarıdan gelen ışık (0–1) ve tonu.</summary>
            public float yagmur, kar, ruzgar, isik = 1f;
            public Color ton = Color.white;

            const int BoncukEnCok = 90, AkanEnCok = 10, IzEnCok = 26, TaneEnCok = 36;
            const float IzOmur = 5f, AkanEnBuyuk = 5.2f;

            struct Boncuk { public float x, y, r, hedef; }
            struct Tane { public float x, y, r, yas, omur, aci; public bool yildiz; }
            class Akan
            {
                public bool canli, hareketli;
                public float x, y, r, v, bekle, faz, izYol, kalYol;
                public readonly Vector2[] iz = new Vector2[IzEnCok];
                public readonly float[] izAn = new float[IzEnCok];
                public int izBas, izSay;
            }

            readonly List<Boncuk> boncuk = new List<Boncuk>(BoncukEnCok);
            readonly List<Tane> tane = new List<Tane>(TaneEnCok);
            readonly Akan[] akan = new Akan[AkanEnCok];
            readonly System.Random rnd = new System.Random();
            float zaman, boncukBirikim, taneBirikim, akanSonraki;

            static readonly Color GovdeRenk = new Color(0.03f, 0.04f, 0.06f), IzRenk = new Color(0.80f, 0.86f, 0.94f);
            static readonly float[] IzSev = { 0.11f, 0.07f, 0.035f };

            public AmdCamCizim(float w, float h)
            {
                W = w; H = h;
                pickingMode = PickingMode.Ignore;
                style.position = Position.Absolute;
                style.left = 0f; style.top = 0f; style.width = w; style.height = h;
                for (int i = 0; i < akan.Length; i++) akan[i] = new Akan();
                generateVisualContent += Ciz;
            }

            float R() => (float)rnd.NextDouble();

            /// <summary>Camda çizilecek bir şey var mı (yoksa öğe gizlenir, çizim yapılmaz).</summary>
            public bool Aktif
            {
                get
                {
                    if (boncuk.Count > 0 || tane.Count > 0) return true;
                    foreach (var a in akan) if (a.canli) return true;
                    return false;
                }
            }

            Akan BosAkan()
            {
                foreach (var a in akan) if (!a.canli) return a;
                return null;
            }

            void AkanBaslat(Akan a, float x, float y, float r)
            {
                a.canli = a.hareketli = true;
                a.x = x; a.y = y; a.r = r;
                a.v = 0f; a.bekle = 0.2f + 0.8f * R(); a.faz = 20f * R();
                a.izYol = a.kalYol = 0f;
                a.izBas = a.izSay = 0;
            }

            void IzEkle(Akan a, Vector2 p)
            {
                if (a.izSay == IzEnCok) { a.izBas = (a.izBas + 1) % IzEnCok; a.izSay--; }
                int i = (a.izBas + a.izSay) % IzEnCok;
                a.iz[i] = p;
                a.izAn[i] = zaman;
                a.izSay++;
            }

            /// <summary>Benzetimi dt saniye ilerletir.</summary>
            public void Ilerle(float dt)
            {
                if (dt <= 0f) return;
                zaman += dt;
                float yag = Mathf.Clamp01(yagmur / 0.6f);            // 0–1: yağmur var mı
                float firtina = Mathf.Clamp01((yagmur - 0.6f) / 0.4f);

                // --- boncuklar: yağmurda cama konar (rastgele yer), yavaşça büyür; yağmur kesilince küçülerek kurur
                int hedefSayi = Mathf.RoundToInt(BoncukEnCok * (0.72f * yag + 0.28f * firtina));
                if (yag > 0.02f)
                {
                    boncukBirikim += dt * (2f + 9f * yagmur);
                    while (boncukBirikim >= 1f)
                    {
                        boncukBirikim -= 1f;
                        if (boncuk.Count >= hedefSayi) continue;
                        float k = R();
                        boncuk.Add(new Boncuk { x = R() * W, y = R() * H, r = 0f, hedef = 0.7f + 2.0f * k * k });
                    }
                }
                else boncukBirikim = 0f;
                float kuru = yag > 0.02f ? 0f : (kar > 0.02f ? 0.03f : 0.10f);   // yağmur yokken küçülme hızı (px/sn)
                for (int i = boncuk.Count - 1; i >= 0; i--)
                {
                    var b = boncuk[i];
                    if (kuru > 0f) b.hedef -= dt * kuru;
                    else b.hedef += dt * 0.035f * yagmur * (0.3f + 0.35f * (i % 5));   // üstüne yağdıkça büyür (boncuktan boncuğa farklı)
                    b.r = Mathf.MoveTowards(b.r, Mathf.Max(0f, b.hedef), dt * 2.5f);
                    if (b.hedef <= 0.1f) { boncuk.RemoveAt(i); continue; }
                    if (b.hedef > 3.3f)
                    {
                        // ağırlaştı: süzülmeye başlar (boş yer yoksa bekler)
                        var a = BosAkan();
                        if (a != null) { AkanBaslat(a, b.x, b.y, b.r); boncuk.RemoveAt(i); continue; }
                        b.hedef = 3.3f;
                    }
                    boncuk[i] = b;
                }

                // --- üst kenardan (kepengin altından) gelen damlalar
                if (yag > 0.02f)
                {
                    if (zaman >= akanSonraki)
                    {
                        akanSonraki = zaman + Mathf.Lerp(5f, 1.6f, yagmur) * (0.6f + 0.8f * R());
                        var a = BosAkan();
                        if (a != null) { AkanBaslat(a, (0.04f + 0.92f * R()) * W, -3f, 2.6f + 1.0f * R()); a.bekle = 0f; }
                    }
                }
                else akanSonraki = zaman + 1f;

                // --- süzülen damlalar
                for (int i = 0; i < akan.Length; i++)
                {
                    var a = akan[i];
                    if (!a.canli) continue;
                    if (a.hareketli)
                    {
                        if (a.bekle > 0f) a.bekle -= dt;
                        else
                        {
                            // büyük damla hızlı; küçük damla tutuk tutuk iner (arada takılır)
                            float vh = Mathf.Clamp(8f + 20f * (a.r - 2.2f), 6f, 70f);
                            a.v = Mathf.MoveTowards(a.v, vh, dt * 40f);
                            float yol = a.v * dt;
                            a.y += yol;
                            a.x += (Mathf.PerlinNoise(a.faz, a.y * 0.045f) - 0.5f) * yol * 0.9f - ruzgar * 3f * dt;
                            a.izYol += yol;
                            a.kalYol += yol;
                            if (a.izYol >= 3.5f)
                            {
                                a.izYol = 0f;
                                IzEkle(a, new Vector2(a.x, a.y - a.r * 0.6f));
                                a.r -= 0.012f;   // izde su bırakır
                            }
                            if (a.kalYol >= 17f)
                            {
                                a.kalYol = -8f * R();
                                if (boncuk.Count < BoncukEnCok)
                                {
                                    float kr = 0.55f + 0.45f * R();
                                    boncuk.Add(new Boncuk { x = a.x + (R() - 0.5f) * 1.2f, y = a.y - a.r - 1.5f, r = kr, hedef = kr });
                                }
                            }
                            if (a.r < 3.4f && R() < dt * 0.5f) { a.bekle = 0.3f + 1.2f * R(); a.v = 0f; }
                            if (a.r < 1.7f)
                            {
                                if (boncuk.Count < BoncukEnCok) boncuk.Add(new Boncuk { x = a.x, y = a.y, r = a.r, hedef = a.r });
                                a.hareketli = false;
                            }
                            else if (a.y > H + a.r + 3f) a.hareketli = false;
                        }
                    }
                    if (a.hareketli)
                    {
                        // yolundaki boncukları yutar (büyür, takıldıysa yeniden yola çıkar)
                        for (int j = boncuk.Count - 1; j >= 0; j--)
                        {
                            var b = boncuk[j];
                            float dx = b.x - a.x, dy = b.y - a.y, m = a.r + b.r * 0.7f;
                            if (dx * dx + dy * dy >= m * m) continue;
                            a.r = Mathf.Min(AkanEnBuyuk, Mathf.Sqrt(a.r * a.r + 0.6f * b.r * b.r));
                            a.bekle = 0f;
                            boncuk.RemoveAt(j);
                        }
                        // başka bir damlayla birleşir: alttaki kalır, üstteki ona katılır (izi kendi kendine solar)
                        for (int j = i + 1; j < akan.Length; j++)
                        {
                            var c = akan[j];
                            if (!c.canli || !c.hareketli) continue;
                            float dx = c.x - a.x, dy = c.y - a.y, m = (a.r + c.r) * 0.85f;
                            if (dx * dx + dy * dy >= m * m) continue;
                            Akan kalan = a.y >= c.y ? a : c, giden = kalan == a ? c : a;
                            kalan.r = Mathf.Min(AkanEnBuyuk, Mathf.Sqrt(kalan.r * kalan.r + giden.r * giden.r));
                            kalan.bekle = 0f;
                            IzEkle(giden, new Vector2(kalan.x, kalan.y));
                            giden.hareketli = false;
                            if (giden == a) break;
                        }
                    }
                    while (a.izSay > 0 && zaman - a.izAn[a.izBas] > IzOmur) { a.izBas = (a.izBas + 1) % IzEnCok; a.izSay--; }
                    if (!a.hareketli && a.izSay == 0) a.canli = false;
                }

                // --- kar: taneler cama yapışır, ağır ağır kayar, erir
                if (kar > 0.02f)
                {
                    taneBirikim += dt * kar * 5f;
                    while (taneBirikim >= 1f)
                    {
                        taneBirikim -= 1f;
                        if (tane.Count >= TaneEnCok) continue;
                        float k = R();
                        float r = 1.1f + 2.3f * k * k;
                        tane.Add(new Tane { x = R() * W, y = R() * H, r = r, yas = 0f, omur = 3f + 4.5f * R(), aci = R() * Mathf.PI, yildiz = r > 2.1f });
                    }
                }
                else taneBirikim = 0f;
                for (int i = tane.Count - 1; i >= 0; i--)
                {
                    var t = tane[i];
                    t.yas += dt;
                    t.y += dt * (1.2f + 0.6f * t.r);
                    t.x -= dt * ruzgar * 1.5f;
                    if (t.yas >= t.omur)
                    {
                        // eridi: bazısı yerinde minik bir damla bırakır
                        if (t.r > 1.8f && boncuk.Count < BoncukEnCok && R() < 0.45f)
                        {
                            float kr = 0.6f + 0.5f * R();
                            boncuk.Add(new Boncuk { x = t.x, y = t.y, r = kr, hedef = kr });
                        }
                        tane.RemoveAt(i);
                        continue;
                    }
                    tane[i] = t;
                }
            }

            static void Daire(Painter2D p, float x, float y, float r)
            {
                p.MoveTo(new Vector2(x + r, y));
                p.Arc(new Vector2(x, y), r, 0f, 360f);
                p.ClosePath();
            }

            /// <summary>Süzülen damla: altı yuvarlak, üstü hızıyla uzayan sivri uç (tek kapalı çevre).</summary>
            static void Damla(Painter2D p, float x, float y, float r, float v)
            {
                float uc = r * (1.5f + Mathf.Min(1.4f, v / 40f));
                p.MoveTo(new Vector2(x, y - uc));
                p.LineTo(new Vector2(x + r, y));
                p.Arc(new Vector2(x, y), r, 0f, 180f);
                p.ClosePath();
            }

            /// <summary>Tanenin o anki yarıçapı: çabuk belirir, ömrünün sonuna doğru eriyerek küçülür.</summary>
            static float TaneR(Tane t) => t.r * Mathf.Clamp01(t.yas * 6f) * (1f - Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(0.55f, 1f, t.yas / t.omur)));

            void Ciz(MeshGenerationContext mgc)
            {
                if (W < 4f || H < 4f || !Aktif) return;
                var p = mgc.painter2D;
                p.lineCap = LineCap.Round;
                p.lineJoin = LineJoin.Round;
                float par = Mathf.Lerp(0.5f, 1f, Mathf.Clamp01(isik));

                // 1) su izleri (yaşa göre üç saydamlık öbeği; her öbek tek çizim)
                for (int k = 0; k < 3; k++)
                {
                    bool cizildi = false;
                    p.BeginPath();
                    foreach (var a in akan)
                    {
                        if (!a.canli) continue;
                        for (int i = 0; i < a.izSay; i++)
                        {
                            int ix = (a.izBas + i) % IzEnCok;
                            float yas = (zaman - a.izAn[ix]) / IzOmur;
                            if ((yas < 0.33f ? 0 : (yas < 0.66f ? 1 : 2)) != k) continue;
                            bool son = i == a.izSay - 1;
                            if (son && !a.hareketli) continue;
                            Vector2 b = son ? new Vector2(a.x, a.y - a.r * 0.6f) : a.iz[(ix + 1) % IzEnCok];
                            p.MoveTo(a.iz[ix]);
                            p.LineTo(b);
                            cizildi = true;
                        }
                    }
                    if (!cizildi) continue;
                    p.strokeColor = new Color(IzRenk.r, IzRenk.g, IzRenk.b, IzSev[k] * par);
                    p.lineWidth = 1.6f;
                    p.Stroke();
                }

                // 2) damlaların gövdesi (koyu, saydam: damla arkasını karartır)
                bool govde = false;
                p.BeginPath();
                foreach (var b in boncuk)
                    if (b.r > 1.1f) { Daire(p, b.x, b.y, b.r); govde = true; }
                foreach (var a in akan)
                    if (a.canli && a.hareketli) { Damla(p, a.x, a.y, a.r, a.v); govde = true; }
                if (govde)
                {
                    p.fillColor = new Color(GovdeRenk.r, GovdeRenk.g, GovdeRenk.b, 0.22f);
                    p.Fill();
                }

                // 3) damlanın alt yarısındaki açıklık (dışarının ışığı damlada ters döner); minik boncuklar yalnız bu
                var acik = Color.Lerp(new Color(0.84f, 0.89f, 0.96f), ton, 0.45f);
                bool isikli = false;
                p.BeginPath();
                foreach (var b in boncuk)
                {
                    if (b.r <= 0.25f) continue;
                    if (b.r > 1.1f) Daire(p, b.x, b.y + b.r * 0.30f, b.r * 0.60f);
                    else Daire(p, b.x, b.y, b.r);
                    isikli = true;
                }
                foreach (var a in akan)
                    if (a.canli && a.hareketli) { Daire(p, a.x, a.y + a.r * 0.30f, a.r * 0.62f); isikli = true; }
                if (isikli)
                {
                    p.fillColor = new Color(acik.r, acik.g, acik.b, 0.24f * par);
                    p.Fill();
                }

                // 4) küçük parlak nokta (sol üstte)
                bool parlak = false;
                p.BeginPath();
                foreach (var b in boncuk)
                    if (b.r > 1.1f) { Daire(p, b.x - b.r * 0.32f, b.y - b.r * 0.36f, Mathf.Max(0.4f, b.r * 0.2f)); parlak = true; }
                foreach (var a in akan)
                    if (a.canli && a.hareketli) { Daire(p, a.x - a.r * 0.32f, a.y - a.r * 0.36f, Mathf.Max(0.45f, a.r * 0.2f)); parlak = true; }
                if (parlak)
                {
                    p.fillColor = new Color(1f, 1f, 1f, 0.42f * par);
                    p.Fill();
                }

                // 5) kar taneleri: küçükler nokta, irileri altı kollu
                if (tane.Count > 0)
                {
                    var beyaz = new Color(0.94f, 0.97f, 1f, 0.72f * par);
                    p.BeginPath();
                    bool kol = false;
                    foreach (var t in tane)
                    {
                        float r = TaneR(t);
                        if (!t.yildiz || r < 1.5f) continue;
                        for (int k = 0; k < 3; k++)
                        {
                            float q = t.aci + k * (Mathf.PI / 3f);
                            var d = new Vector2(Mathf.Cos(q), Mathf.Sin(q)) * r;
                            var m = new Vector2(t.x, t.y);
                            p.MoveTo(m - d);
                            p.LineTo(m + d);
                            kol = true;
                        }
                    }
                    if (kol)
                    {
                        p.strokeColor = beyaz;
                        p.lineWidth = 0.75f;
                        p.Stroke();
                    }
                    bool nokta = false;
                    p.BeginPath();
                    foreach (var t in tane)
                    {
                        float r = TaneR(t);
                        if (r < 0.2f) continue;
                        Daire(p, t.x, t.y, t.yildiz && r >= 1.5f ? r * 0.36f : r);
                        nokta = true;
                    }
                    if (nokta)
                    {
                        p.fillColor = beyaz;
                        p.Fill();
                    }
                }
            }
        }

        // ------------------------------------------------------------------ 4) geçen arabanın farları

        /// <summary>
        /// Far ışığının lekeleri (Painter2D; tuvalin tamamı). GameUI her kare Temizle + Ekle ile çokgenleri (tuval pikseli) yazar.
        /// Yumuşak kenar: her çokgen ağırlık merkezine göre beş boyda (dıştan içe) üst üste çizilir, her katman gücün beşte biri.
        /// </summary>
        class AmdFarCizim : VisualElement
        {
            readonly List<Vector2> nokta = new List<Vector2>(64);
            readonly List<int> bas = new List<int>(8);
            readonly List<Color> renk = new List<Color>(8);
            static readonly float[] Katman = { 1.10f, 1.03f, 0.96f, 0.88f, 0.78f };

            public AmdFarCizim()
            {
                pickingMode = PickingMode.Ignore;
                AddToClassList("am-detay-far");
                generateVisualContent += Ciz;
            }

            public bool Bos => bas.Count == 0;
            public void Temizle() { nokta.Clear(); bas.Clear(); renk.Clear(); }

            /// <summary>Yeni çokgen başlatır (ardından Nokta ile köşeleri); renk.a toplam güç.</summary>
            public void Basla(Color c) { bas.Add(nokta.Count); renk.Add(c); }
            public void Nokta(Vector2 p) { nokta.Add(p); }

            void Ciz(MeshGenerationContext mgc)
            {
                if (bas.Count == 0) return;
                var p = mgc.painter2D;
                p.lineJoin = LineJoin.Round;
                for (int k = 0; k < bas.Count; k++)
                {
                    int i0 = bas[k], i1 = k + 1 < bas.Count ? bas[k + 1] : nokta.Count;
                    if (i1 - i0 < 3) continue;
                    Vector2 m = Vector2.zero;
                    for (int i = i0; i < i1; i++) m += nokta[i];
                    m /= (i1 - i0);
                    var c = renk[k];
                    p.fillColor = new Color(c.r, c.g, c.b, c.a / Katman.Length);
                    foreach (float s in Katman)
                    {
                        p.BeginPath();
                        for (int i = i0; i < i1; i++)
                        {
                            var q = m + (nokta[i] - m) * s;
                            if (i == i0) p.MoveTo(q); else p.LineTo(q);
                        }
                        p.ClosePath();
                        p.Fill();
                    }
                }
            }
        }

        // ------------------------------------------------------------------ durum

        AmeEkranEl amdCamEl, amdTelEl;
        AmdCamCizim amdCam;
        AmdFarCizim amdFar;
        VisualElement amdTelIsik, amdBalonKap, amdBalon;
        Label amdBalonBaslik, amdBalonSatir;
        /// <summary>Bildirimin başladığı an ve sıradakinin zamanı (Time.unscaledTime); telefonun tuvaldeki yeri (px).</summary>
        float amdTelBas = -100f, amdTelSonraki, amdTelX, amdTelY;
        /// <summary>Geçen araba: farların ortasının yeri (x; y şerit), yönü (+1 sağa / −1 sola), hızı (m/sn), başladığı an.</summary>
        bool amdFarAktif;
        float amdFarX, amdFarY, amdFarYon, amdFarHiz, amdFarBas, amdFarSonraki;
        Color amdFarRenk;
        readonly List<Vector3> amdKirpA = new List<Vector3>(12), amdKirpB = new List<Vector3>(12);

        const float AmdTelSure = 6.4f;
        /// <summary>Işığın geçtiği açıklık (kepenk aralığı; ana_menu_garaj.py: KAPI_X0 / KAPI_X1 rayların içi, KEPENK_ALT) ve odanın sınırları.</summary>
        const float AmdAralikX0 = 0.31f, AmdAralikX1 = 2.14f, AmdAralikUst = 0.886f;
        const float AmdOdaX0 = -6.4f, AmdOdaX1 = 2.8f, AmdOdaYOn = -7.8f, AmdOdaTavan = 3.0f;
        /// <summary>Farın yerden yüksekliği (m; yol garaj zemininden 14 cm aşağıda), iki far arası (m), en yüksek toplam güç.</summary>
        const float AmdFarZ = 0.52f, AmdFarAra = 1.3f, AmdFarGuc = 0.17f;

        AmgEkran AmdEkranBul(string kod)
        {
            if (amgYer == null || amgYer.ekranlar == null) return null;
            foreach (var a in amgYer.ekranlar)
                if (a != null && a.kod == kod && a.Gecerli) return a;
            return null;
        }

        /// <summary>Yerleşimdeki dörtgene oturan boş sayfa (W tasarım pikseli eninde; UiAnaMenuEsya.cs'teki ekranlar gibi). Yoksa null.</summary>
        AmeEkranEl AmdEkranKur(string kod, float w)
        {
            var a = AmdEkranBul(kod);
            if (a == null) return null;
            var k = new AmeEkranEl { a = a, dis = U.Gecirgen(amgYaziTuval ?? amgTuval, "am-garaj-arma") };   // toon: filtresiz kapta (yazı net)
            k.orta = U.Gecirgen(k.dis, "am-garaj-arma-orta");
            k.ic = U.Gecirgen(k.orta, "am-garaj-arma-ic");
            k.W = w;
            k.H = w / Mathf.Max(0.05f, a.oran);
            k.sayfa = U.Gecirgen(k.ic, "am-takvim-sayfa");
            k.sayfa.style.position = Position.Absolute;
            k.sayfa.style.left = 0f;
            k.sayfa.style.top = 0f;
            k.sayfa.style.width = k.W;
            k.sayfa.style.height = k.H;
            k.dis.style.display = DisplayStyle.None;   // yeri belli olana (ve gösterilecek bir şey olana) kadar
            return k;
        }

        /// <summary>Sayfayı resimdeki dörtgenine oturtur; dörtgenin tuvaldeki merkezini döndürür.</summary>
        static Vector2 AmdEkranYerles(AmeEkranEl k, float dg, float dy)
        {
            var a = k.a;
            float ax = a.ax * dg, ay = a.ay * dy, bx = a.bx * dg, by = a.by * dy, cx = a.cx * dg, cy = a.cy * dy, dx = a.dx * dg, dyy = a.dy * dy;
            float ux = ((bx - ax) + (cx - dx)) * 0.5f, uy = ((by - ay) + (cy - dyy)) * 0.5f;
            float vx = ((dx - ax) + (cx - bx)) * 0.5f, vy = ((dyy - ay) + (cy - by)) * 0.5f;
            var m = new Vector2((ax + bx + cx + dx) * 0.25f, (ay + by + cy + dyy) * 0.25f);
            KsEgikYerles(k.dis, k.orta, k.ic, m.x, m.y, k.W, k.H, ux, uy, vx, vy);
            return m;
        }

        /// <summary>AmgKur'un sonunda (AmcKur'dan sonra: öğeler odanın canlılık katmanının üstünde).</summary>
        void AmdKur()
        {
            float simdi = Time.unscaledTime;
            // 4) farlar: en altta (cam ve telefonun altında)
            amdFar = new AmdFarCizim();
            amgTuval.Add(amdFar);
            U.Goster(amdFar, false);
            amdFarAktif = false;
            amdFarSonraki = simdi + 14f + 20f * (float)amgRastgeleDetay.NextDouble();   // ilk araba menü açıldıktan kısa süre sonra

            // 1) cam
            amdCam = null;
            amdCamEl = AmdEkranKur(AmdCamKod, 380f);
            if (amdCamEl != null)
            {
                amdCam = new AmdCamCizim(amdCamEl.W, amdCamEl.H);
                amdCamEl.sayfa.Add(amdCam);
            }

            // 2) telefon: ekranın ışığı (sayfa: yanınca açık mavi-beyaz, üstünde bildirim kartı), masaya vuran ışık, balon
            amdTelIsik = amdBalonKap = amdBalon = null;
            amdBalonBaslik = amdBalonSatir = null;
            amdTelEl = AmdEkranKur(AmdTelefonKod, 72f);
            if (amdTelEl != null)
            {
                var s = amdTelEl.sayfa;
                s.style.backgroundColor = new Color(0.30f, 0.42f, 0.66f);
                s.style.borderTopLeftRadius = s.style.borderTopRightRadius = s.style.borderBottomLeftRadius = s.style.borderBottomRightRadius = 8f;
                s.style.opacity = 0f;
                AmgTakvimCizgi(s, amdTelEl.W * 0.5f, amdTelEl.H * 0.27f, amdTelEl.W * 0.86f, amdTelEl.H * 0.20f, 0f, new Color(0.96f, 0.97f, 1f, 0.95f));
                AmgTakvimCizgi(s, amdTelEl.W * 0.5f, amdTelEl.H * 0.10f, amdTelEl.W * 0.40f, amdTelEl.H * 0.06f, 0f, new Color(0.96f, 0.97f, 1f, 0.8f));
                amdTelIsik = AmcLekeKur(AnaMenuGaraj.Pus, new Color(0.62f, 0.76f, 1f));
                amdBalonKap = U.Gecirgen(amgTuval, "am-detay-balon-kap");
                // kabın boyu sıfır: balon içerik boyunda kalsın diye alttan oturan mutlak bir ara kapta (yoksa 10 px'e eziliyordu)
                var balonAra = U.Gecirgen(amdBalonKap);
                balonAra.style.position = Position.Absolute;
                balonAra.style.left = 0f;
                balonAra.style.right = 0f;
                balonAra.style.bottom = 0f;
                balonAra.style.flexDirection = FlexDirection.Column;
                balonAra.style.alignItems = Align.Center;
                amdBalon = U.Gecirgen(balonAra, "am-detay-balon");
                U.Gecirgen(amdBalon, "am-detay-balon-nokta");
                var yazilar = U.Gecirgen(amdBalon, "am-detay-balon-yazilar");
                amdBalonBaslik = U.Kalin(yazilar, "", "am-detay-balon-baslik");
                amdBalonSatir = U.Kalin(yazilar, "", "am-detay-balon-satir");
                U.Goster(amdBalonKap, false);
            }
            amdTelBas = -100f;
            amdTelSonraki = simdi + 20f + 20f * (float)amgRastgeleDetay.NextDouble();
        }

        /// <summary>Ayrıntıların zamanlaması için (amgRastgele AmgKur'un sonunda, AmcKur'dan sonra kurulur: ona bağlı kalınmaz).</summary>
        readonly System.Random amgRastgeleDetay = new System.Random();

        /// <summary>AmgSifirla'dan: öğeler ekranla birlikte gitti.</summary>
        void AmdSifirla()
        {
            amdCamEl = amdTelEl = null;
            amdCam = null;
            amdFar = null;
            amdTelIsik = amdBalonKap = amdBalon = null;
            amdBalonBaslik = amdBalonSatir = null;
            amdFarAktif = false;
            amdTelBas = -100f;
        }

        /// <summary>AmgOlcekle'den (ekran boyu değişince).</summary>
        void AmdYerles()
        {
            if (amgTuval == null || amgDg < 2f || amgDy < 2f) return;
            if (amdCamEl != null) AmdEkranYerles(amdCamEl, amgDg, amgDy);
            if (amdTelEl != null)
            {
                var m = AmdEkranYerles(amdTelEl, amgDg, amgDy);
                amdTelX = m.x; amdTelY = m.y;
                float s = amgDg / 1920f;
                if (amdTelIsik != null)
                {
                    amdTelIsik.style.left = m.x - 80f * s;
                    amdTelIsik.style.top = m.y - 24f * s;
                    amdTelIsik.style.width = 160f * s;
                    amdTelIsik.style.height = 48f * s;
                }
                if (amdBalonKap != null)
                {
                    amdBalonKap.style.left = m.x - 150f;
                    amdBalonKap.style.top = m.y;
                    float o = Mathf.Clamp(s, 0.85f, 1.8f);
                    amdBalonKap.style.scale = new Scale(new Vector3(o, o, 1f));
                }
            }
        }

        /// <summary>AmgIsikCanlandir'ın sonunda (her ~33 ms). dt: geçen süre (sn; en çok 0,2).</summary>
        void AmdCanlandir(float simdi, float dt)
        {
            if (amgTuval == null || amgDg < 2f || amgDy < 2f) return;
            AmdCamYaz(dt);
            AmdTelefonYaz(simdi);
            AmdFarYaz(simdi, dt);
        }

        // ------------------------------------------------------------------ 1) cam

        void AmdCamYaz(float dt)
        {
            if (amdCam == null) return;
            amdCam.yagmur = amgYagmurSev;
            amdCam.kar = amgKarSev;
            amdCam.ruzgar = amgRuzgarSev;
            amdCam.isik = Mathf.Clamp01(0.35f + 0.65f * amgKapiGuc);
            amdCam.ton = amgKapiRenk;
            amdCam.Ilerle(dt);
            bool aktif = amdCam.Aktif;
            U.Goster(amdCamEl.dis, aktif);
            if (aktif) amdCam.MarkDirtyRepaint();
        }

        // ------------------------------------------------------------------ 2) telefon

        void AmdTelefonYaz(float simdi)
        {
            if (amdTelEl == null) return;
            // u254: dizüstü kapalıyken (iş kapandı) yeni sipariş bildirimi gelmez; kapanırken gelmekte olan hemen söner
            bool dizustuKapali = AmkKonum("dizustu") > 0.01f;   // dil:yok
            if (dizustuKapali && simdi - amdTelBas < AmdTelSure) amdTelBas = simdi - AmdTelSure;
            if (dizustuKapali) amdTelSonraki = Mathf.Max(amdTelSonraki, simdi + 3f);
            if (!dizustuKapali && (AnaMenuDetay.BildirimIste || (simdi >= amdTelSonraki && simdi - amdTelBas > AmdTelSure)))
            {
                AnaMenuDetay.BildirimIste = false;
                amdTelBas = simdi;
                amdTelSonraki = simdi + 20f + 40f * (float)amgRastgeleDetay.NextDouble();   // 20–60 sn'de bir
                var dukkanlar = GameData.Shops;
                string ad = dukkanlar != null && dukkanlar.Length > 0 ? dukkanlar[amgRastgeleDetay.Next(dukkanlar.Length)].name : "Burger Queen";   // dil:yok (dükkan adı)
                double tutar = Math.Round(8.5 + 33.5 * amgRastgeleDetay.NextDouble(), 1);
                amdBalonBaslik.text = Dil.L("Yeni sipariş");
                amdBalonSatir.text = ad + " · " + Dil.Para(tutar, false);
            }
            float t = simdi - amdTelBas;
            bool acik = t >= 0f && t < AmdTelSure;
            U.Goster(amdTelEl.dis, acik);
            U.Goster(amdBalonKap, acik);
            if (!acik)
            {
                if (amdTelIsik != null) AmcGizle(amdTelIsik);
                return;
            }
            // ekran: çabuk yanar, 5,5. saniyeden sonra söner
            float ekran = Mathf.Clamp01(t / 0.25f) * (1f - Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(5.5f, AmdTelSure, t)));
            amdTelEl.sayfa.style.opacity = 0.85f * ekran;
            if (amdTelIsik != null) amdTelIsik.style.opacity = 0.10f * ekran;
            // titreşim: iki kısa vızıltı (0–0,35 ve 0,5–0,85 sn)
            float vizilti = (t < 0.35f || (t >= 0.5f && t < 0.85f)) ? 1f : 0f;
            float s = amgDg / 1920f;
            float tx = vizilti * 0.8f * s * Mathf.Sin(t * 175f), ty = vizilti * 0.35f * s * Mathf.Sin(t * 131f + 1f);
            amdTelEl.dis.style.translate = new Translate(tx, ty);
            // balon: telefondan yukarı doğru belirir, 4,2. saniyeden sonra söner
            float gir = Mathf.SmoothStep(0f, 1f, Mathf.Clamp01((t - 0.15f) / 0.3f)), cik = Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(4.2f, 4.8f, t));
            amdBalon.style.opacity = gir * (1f - cik);
            amdBalon.style.translate = new Translate(vizilti * 0.6f * Mathf.Sin(t * 175f), 6f * (1f - gir) - 3f * cik);
        }

        // ------------------------------------------------------------------ 4) farlar

        /// <summary>g çokgeninin n·p ≥ d yarı uzayında kalan kısmı (dışbükey çokgen kırpma) → c.</summary>
        static void AmdKirp(List<Vector3> g, List<Vector3> c, Vector3 n, float d)
        {
            c.Clear();
            int k = g.Count;
            for (int i = 0; i < k; i++)
            {
                Vector3 a = g[i], b = g[(i + 1) % k];
                float fa = Vector3.Dot(n, a) - d, fb = Vector3.Dot(n, b) - d;
                if (fa >= 0f) c.Add(a);
                if ((fa >= 0f) != (fb >= 0f)) c.Add(a + (b - a) * (fa / (fa - fb)));
            }
        }

        /// <summary>amdKirpA'daki çokgeni sırayla verilen yarı uzaylarla kırpar; sonuç yine amdKirpA'da.</summary>
        void AmdKirpHepsi(params Vector4[] duzlemler)
        {
            foreach (var q in duzlemler)
            {
                if (amdKirpA.Count < 3) { amdKirpA.Clear(); return; }
                AmdKirp(amdKirpA, amdKirpB, new Vector3(q.x, q.y, q.z), q.w);
                amdKirpA.Clear();
                amdKirpA.AddRange(amdKirpB);
            }
            if (amdKirpA.Count < 3) amdKirpA.Clear();
        }

        void AmdAralikYaz()
        {
            amdKirpA.Clear();
            amdKirpA.Add(new Vector3(AmdAralikX0, 0f, AmdAralikUst));
            amdKirpA.Add(new Vector3(AmdAralikX1, 0f, AmdAralikUst));
            amdKirpA.Add(new Vector3(AmdAralikX1, 0f, 0f));
            amdKirpA.Add(new Vector3(AmdAralikX0, 0f, 0f));
        }

        /// <summary>amdKirpA'daki (odadaki) çokgeni resme düşürüp far katmanına ekler.</summary>
        void AmdFarCokgenEkle(Color c)
        {
            if (amdKirpA.Count < 3) return;
            amdFar.Basla(c);
            foreach (var w in amdKirpA)
            {
                AmcIzdusum(w.x, w.y, w.z, out float u, out float v, out _);
                amdFar.Nokta(new Vector2(u * amgDg, v * amgDy));
            }
        }

        /// <summary>
        /// Bir farın (L; dışarıda) kepenk aralığından içeri düşürdüğü ışık: zemindeki ve sağ yan duvardaki leke. Aralığın
        /// dörtgeni L'den geçen ışınlarla o yüzeye izdüşürülür, odanın sınırlarına ve kameranın önüne kırpılır.
        /// </summary>
        void AmdFarLeke(Vector3 L, Color c)
        {
            // kameranın görüş alanı (biraz paylı): önünde en az 2,6 m (zemin resmin alt kenarında ~3,1 m'de biter), sağ ve sol
            // kenarın %15 dışına kadar. Böylece çokgen resmin çok dışına taşmaz (yumuşak kenar ağırlık merkezine göre ölçeklenir).
            float yan = amcTw * 0.575f;   // yarım görüş tanjantı (TW / 2) × 1,15
            var kam = new Vector4(amcSin, amcCos, 0f, amcKx * amcSin + amcKy * amcCos + 2.6f);
            float sgx = yan * amcSin - amcCos, sgy = yan * amcCos + amcSin, slx = yan * amcSin + amcCos, sly = yan * amcCos - amcSin;
            var sag = new Vector4(sgx, sgy, 0f, sgx * amcKx + sgy * amcKy);
            var sol = new Vector4(slx, sly, 0f, slx * amcKx + sly * amcKy);
            // zemin: fardan aşağı inen ışınlar
            AmdAralikYaz();
            AmdKirpHepsi(new Vector4(0f, 0f, -1f, -(L.z - 0.05f)));
            for (int i = 0; i < amdKirpA.Count; i++)
            {
                var g = amdKirpA[i];
                float s = L.z / (L.z - g.z);
                amdKirpA[i] = new Vector3(L.x + (g.x - L.x) * s, L.y + (g.y - L.y) * s, 0f);
            }
            AmdKirpHepsi(new Vector4(-1f, 0f, 0f, -AmdOdaX1), new Vector4(1f, 0f, 0f, AmdOdaX0), new Vector4(0f, 1f, 0f, AmdOdaYOn),
                         new Vector4(0f, -1f, 0f, 0f), kam, sag, sol);
            AmdFarCokgenEkle(c);
            // sağ yan duvar: fardan sağa (+x) giden ışınlar
            AmdAralikYaz();
            AmdKirpHepsi(new Vector4(1f, 0f, 0f, L.x + 0.08f));
            for (int i = 0; i < amdKirpA.Count; i++)
            {
                var g = amdKirpA[i];
                float s = (AmdOdaX1 - L.x) / (g.x - L.x);
                amdKirpA[i] = new Vector3(AmdOdaX1 - 0.01f, L.y + (g.y - L.y) * s, L.z + (g.z - L.z) * s);
            }
            AmdKirpHepsi(new Vector4(0f, 0f, 1f, 0f), new Vector4(0f, 0f, -1f, -AmdOdaTavan), new Vector4(0f, 1f, 0f, AmdOdaYOn),
                         new Vector4(0f, -1f, 0f, 0f), kam, sag, sol);
            AmdFarCokgenEkle(new Color(c.r, c.g, c.b, c.a * 0.85f));   // duvar ışığı zemine göre biraz daha sönük
        }

        void AmdFarYaz(float simdi, float dt)
        {
            if (amdFar == null) return;
            bool karanlik = amgDonem == AnaMenuIsik.Donem.Aksam || amgDonem == AnaMenuIsik.Donem.Gece;
            if (!amdFarAktif)
            {
                bool iste = AnaMenuDetay.FarIste;
                if (!iste && (!karanlik || simdi < amdFarSonraki))
                {
                    if (!karanlik) amdFarSonraki = Mathf.Max(amdFarSonraki, simdi + 8f);   // hava kararınca hemen değil, biraz sonra
                    return;
                }
                AnaMenuDetay.FarIste = false;
                var r = amgRastgeleDetay;
                amdFarAktif = true;
                amdFarBas = simdi;
                amdFarYon = r.NextDouble() < 0.5 ? 1f : -1f;
                // sağdan akan trafik: yakın şerit sağa (+x), uzak şerit sola (park etmiş arabayla orta çizgi arasından)
                amdFarY = amdFarYon > 0f ? 4.5f + 0.7f * (float)r.NextDouble() : 7.3f + 0.6f * (float)r.NextDouble();
                amdFarHiz = 3.5f + 2.5f * (float)r.NextDouble();   // yavaş bir sokak: 13–22 km/sa
                amdFarX = amdFarYon > 0f ? -17f : 20f;
                amdFarRenk = r.NextDouble() < 0.6 ? new Color(1f, 0.90f, 0.72f) : new Color(0.86f, 0.92f, 1f);   // halojen / LED
                amdFarSonraki = simdi + 30f + 60f * (float)r.NextDouble();   // 30–90 sn'de bir
                U.Goster(amdFar, true);
            }
            amdFarX += amdFarYon * amdFarHiz * dt;
            // farlar ileriye bakar: araba aralığa yaklaşırken ışık içeri vurur, hizasına gelince kesilir
            const float ortaX = (AmdAralikX0 + AmdAralikX1) * 0.5f;
            float dx = ortaX - amdFarX, uzak = Mathf.Sqrt(dx * dx + amdFarY * amdFarY);
            float yon = Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(0.12f, 0.6f, amdFarYon * dx / Mathf.Max(0.01f, uzak)));
            float guc = AmdFarGuc * yon / (1f + (uzak / 10f) * (uzak / 10f)) * Mathf.Clamp01((simdi - amdFarBas) / 1.2f);
            amdFar.Temizle();
            if (amdFarYon * dx <= 0.3f)
            {
                // geçti: ışık artık içeri vurmuyor
                amdFarAktif = false;
                U.Goster(amdFar, false);
                amdFar.MarkDirtyRepaint();
                return;
            }
            if (guc > 0.003f)
            {
                var c = new Color(amdFarRenk.r, amdFarRenk.g, amdFarRenk.b, guc * 0.5f);   // iki far: her biri yarısı
                AmdFarLeke(new Vector3(amdFarX, amdFarY - AmdFarAra * 0.5f, AmdFarZ), c);
                AmdFarLeke(new Vector3(amdFarX, amdFarY + AmdFarAra * 0.5f, AmdFarZ), c);
            }
            amdFar.MarkDirtyRepaint();
        }
    }
}
