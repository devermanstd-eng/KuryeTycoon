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

        /// <summary>Deneme: true yapılınca telefona hemen bildirim düşer / hemen bir araba geçer (u400: farlar yalnız akşam / gece
        /// döneminde; gündüz istek yok sayılır); arayüz false'a çeker.</summary>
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
    ///  4) Akşam / gece döneminde 15–40 sn'de bir sokaktan araba geçer: farları kepenk aralığından içeri vurur (u400'de yeniden
    ///     yazıldı: AmdFarYaz). Zeminde eşikten içeri genişleyip sönen, yumuşak kenarlı sıcak bir ışık yelpazesi 1,2–2 sn'de
    ///     süpürülür; yalnız boş zemine düşer (Resources/UI/AnaMenu/garaj_far_maske.png: eşyalar ve duvarlar hariç) ve aralığın
    ///     kendisi hafifçe aydınlanır. Gündüz, grafik kalitesi Düşük'te ya da maske yokken çizilmez.
    /// Yerleşimde "cam" / "telefon" yoksa (eski garaj_yerlesim.json) o ayrıntı çizilmez (farlarda yalnız aralığın aydınlanması).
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
        /// u400: far ışığının çizimi (tuvalin tamamı; tek örgü, dokusu far maskesi). Eskiden Painter2D ile düz renkli çokgenlerdi
        /// (kenarı sert, eşyaların üstüne boyanıyordu). Şimdi: zemindeki ışık yelpazesi Sutun × Satir köşeli bir örgü; yumuşak
        /// kenar ve sönüm KÖŞE ALFASINDAN (köşeler arası doğrusal geçiş), eşyalardan sakınma DOKUDAN gelir: her köşenin uv'si
        /// tuvaldeki yeridir, doku (AnaMenuGaraj.FarMaske) yalnız boş zeminde ve kepenk aralığında opak. Ek dört köşe: aralığın
        /// kendisi (dışarıdaki yolun aydınlanması; üstte sönük, altta belirgin). GameUI her kare yer / alfa / kapi yazar.
        /// </summary>
        class AmdFarCizim : VisualElement
        {
            public const int Sutun = 11, Satir = 11;
            /// <summary>Yelpazenin enine (−1 sol kenar ışını … +1 sağ kenar ışını) ve boyuna (0 eşik … 1 en uzak) köşe yerleri:
            /// kenarlarda ve eşiğe yakın sık (alfa orada hızlı değişir).</summary>
            public static readonly float[] SutunYer = { -1f, -0.86f, -0.7f, -0.5f, -0.25f, 0f, 0.25f, 0.5f, 0.7f, 0.86f, 1f };
            public static readonly float[] SatirYer = { 0f, 0.03f, 0.08f, 0.15f, 0.24f, 0.35f, 0.47f, 0.6f, 0.73f, 0.86f, 1f };

            /// <summary>Örgü köşelerinin tuvaldeki yeri (piksel; satır satır) ve alfası (0–1; güç dahil).</summary>
            public readonly Vector2[] yer = new Vector2[Sutun * Satir];
            public readonly float[] alfa = new float[Sutun * Satir];
            /// <summary>Kepenk aralığının köşeleri (tuval pikseli): sol üst, sağ üst, sağ alt, sol alt; alt kenardaki alfa (0 = çizilmez).</summary>
            public readonly Vector2[] kapi = new Vector2[4];
            public float kapiAlfa;
            public Color renk = Color.white;
            /// <summary>Tuvalin boyu (piksel; uv = yer / boy) ve maske dokusu. dolu = false: hiçbir şey çizilmez.</summary>
            public float tuvalG, tuvalY;
            public Texture2D maske;
            public bool dolu;

            readonly Vertex[] kose = new Vertex[Sutun * Satir + 4];
            readonly ushort[] dizin = new ushort[((Sutun - 1) * (Satir - 1) + 1) * 6];

            public AmdFarCizim()
            {
                pickingMode = PickingMode.Ignore;
                AddToClassList("am-detay-far");
                int k = 0;
                for (int j = 0; j < Satir - 1; j++)
                    for (int i = 0; i < Sutun - 1; i++)
                    {
                        ushort a = (ushort)(j * Sutun + i), b = (ushort)(a + 1), d = (ushort)(a + Sutun), c = (ushort)(d + 1);
                        // ekran y aşağı: sol üst, sağ üst, sağ alt (saat yönü) + sol üst, sağ alt, sol alt (UiKayitlarAfis.cs ile aynı)
                        dizin[k++] = a; dizin[k++] = b; dizin[k++] = c;
                        dizin[k++] = a; dizin[k++] = c; dizin[k++] = d;
                    }
                ushort q = (ushort)(Sutun * Satir);
                dizin[k++] = q; dizin[k++] = (ushort)(q + 1); dizin[k++] = (ushort)(q + 2);
                dizin[k++] = q; dizin[k++] = (ushort)(q + 2); dizin[k++] = (ushort)(q + 3);
                generateVisualContent += Ciz;
            }

            Vertex Kose(Vector2 p, float a, Rect uvb)
            {
                var c = renk;
                c.a = Mathf.Clamp01(a);
                return new Vertex
                {
                    position = new Vector3(p.x, p.y, Vertex.nearZ),
                    tint = c,
                    // doku tuvalin tamamına serili (v yukarı: resmin üstü v = 1)
                    uv = new Vector2(uvb.xMin + Mathf.Clamp01(p.x / tuvalG) * uvb.width, uvb.yMin + (1f - Mathf.Clamp01(p.y / tuvalY)) * uvb.height)
                };
            }

            void Ciz(MeshGenerationContext mgc)
            {
                if (!dolu || maske == null || tuvalG < 2f || tuvalY < 2f) return;
                var md = mgc.Allocate(kose.Length, dizin.Length, maske);
                var uvb = md.uvRegion;
                int n = Sutun * Satir;
                for (int i = 0; i < n; i++) kose[i] = Kose(yer[i], alfa[i], uvb);
                kose[n] = Kose(kapi[0], kapiAlfa * 0.35f, uvb);
                kose[n + 1] = Kose(kapi[1], kapiAlfa * 0.35f, uvb);
                kose[n + 2] = Kose(kapi[2], kapiAlfa, uvb);
                kose[n + 3] = Kose(kapi[3], kapiAlfa, uvb);
                md.SetAllVertices(kose);
                md.SetAllIndices(dizin);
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
        /// <summary>Geçen araba (u400): yönü (+1 sağa / −1 sola), geçişin başladığı an ve süresi (sn), sıradaki arabanın zamanı.</summary>
        bool amdFarAktif;
        float amdFarYon, amdFarBas, amdFarSure, amdFarSonraki;

        const float AmdTelSure = 6.4f;
        /// <summary>Işığın geçtiği açıklık (kepenk aralığı; ana_menu_garaj.py: KAPI_X0 / KAPI_X1 rayların içi).</summary>
        const float AmdAralikX0 = 0.31f, AmdAralikX1 = 2.14f;
        /// <summary>
        /// u400 far ışığı: AmdFarSokakY arabanın eşikten uzaklığı (m), AmdFarDerin ışığın zeminde eşikten içeri uzandığı derinlik
        /// (m; sonunda sıfıra söner), AmdFarUzakBas → Son arabanın aralığın ortasına yatay uzaklığı (geçiş boyunca; ışık bu yüzden
        /// eğikten dike süpürülür), AmdFarGuc en yüksek alfa (düşük: aydınlatır, beyazlatmaz), AmdFarKapiGuc aralığın (dışarıdaki
        /// yolun) aydınlanması (zemindekinin oranı). Renk sıcak sarımsı beyaz (halojen); eski soğuk "LED" beyazı kaldırıldı.
        /// </summary>
        const float AmdFarSokakY = 5.5f, AmdFarDerin = 4.6f, AmdFarUzakBas = 6f, AmdFarUzakSon = 0.4f, AmdFarGuc = 0.30f, AmdFarKapiGuc = 0.45f;
        static readonly Color AmdFarRenk = new Color(1f, 0.90f, 0.68f);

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
            // 4) farlar: en altta (cam ve telefonun altında). u400: dokusu far maskesi (yoksa hiç çizilmez)
            amdFar = new AmdFarCizim { maske = AnaMenuGaraj.FarMaske, renk = AmdFarRenk };
            amgTuval.Add(amdFar);
            U.Goster(amdFar, false);
            amdFarAktif = false;
            amdFarSonraki = simdi + 10f + 12f * (float)amgRastgeleDetay.NextDouble();   // ilk araba menü açıldıktan kısa süre sonra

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

        /// <summary>
        /// u400 (kullanıcı: "akşam arabaların farları içeri ışık olarak girsin demiştik ama çok kötü duruyor"). Eskisinin kusurları:
        /// düz renkli çokgenler (beş boyda üst üste: kenarı basamaklı / sert), tuvalin en üstünde maskesiz çizildiği için
        /// bisikletin, masanın, kolilerin ÜSTÜNE boyanıyordu (sağ duvardaki leke doğrudan masaya ve panoya düşüyordu), iki far
        /// için iki ayrı çokgen üst üste biniyordu, kamera düzlemlerine kırpılan kenarlar düz kesikti, geçiş 3–5 sn sürüp
        /// ağır ağır sürünüyordu ve arabaların %40'ı soğuk mavi-beyazdı (mor gece paletinde "beyazlatma" gibi).
        /// Yenisi: yalnız akşam / gece döneminde (yagmur_gece / kar_gece dahil) ve grafik kalitesi Düşük değilken, 15–40 sn'de
        /// bir, 1,2–2 sn süren tek geçiş. Araba sokakta aralığın ortasına doğru yaklaşır (yatay uzaklık AmdFarUzakBas → Son);
        /// ışık aralığın iki kenarından geçen ışınların arasındaki yelpazedir: eşikte aralık kadar dar, içeri doğru genişler ve
        /// söner, araba yaklaştıkça eğikten dike süpürülür (araba sağa gidiyorsa leke sağdan sola, sola gidiyorsa soldan sağa).
        /// Yalnız ZEMİNE düşer (far maskesi: eşyaların üstü ve duvarlar hariç) + aralığın kendisi hafifçe aydınlanır. Yumuşak
        /// giriş / çıkış (zarf), düşük alfa, sıcak renk. Yerler odanın kamerasıyla resme düşer (AmcIzdusum): perspektif doğru.
        /// Deneme: Kurye Tycoon > Deneme: Ana menü ışığı > Ayrıntı: şimdi araba geçsin (dönem akşam / gece olmalı).
        /// </summary>
        void AmdFarYaz(float simdi, float dt)
        {
            if (amdFar == null) return;
            bool karanlik = amgDonem == AnaMenuIsik.Donem.Aksam || amgDonem == AnaMenuIsik.Donem.Gece;
            bool acik = karanlik && amdFar.maske != null && GrafikKalitesi.Seviye != GrafikKalitesi.Dusuk;
            if (!amdFarAktif)
            {
                bool iste = AnaMenuDetay.FarIste;
                if (iste && !acik)
                {
                    // deneme isteği gündüz / düşük kalitede / maskesiz yerine getirilmez (eskiden gündüz de geçiyordu)
                    AnaMenuDetay.FarIste = iste = false;
                    Debug.Log("Kurye Tycoon · ana menü farları: yalnız akşam / gece döneminde, grafik kalitesi Düşük değilken ve garaj_far_maske.png varken çizilir.");   // dil:yok
                }
                if (!iste && (!acik || simdi < amdFarSonraki))
                {
                    if (!acik) amdFarSonraki = Mathf.Max(amdFarSonraki, simdi + 8f);   // hava kararınca hemen değil, biraz sonra
                    return;
                }
                AnaMenuDetay.FarIste = false;
                var r = amgRastgeleDetay;
                amdFarAktif = true;
                amdFarBas = simdi;
                amdFarSure = 1.2f + 0.8f * (float)r.NextDouble();            // 1,2–2 sn
                amdFarYon = r.NextDouble() < 0.5 ? 1f : -1f;
                amdFarSonraki = simdi + 15f + 25f * (float)r.NextDouble();   // 15–40 sn'de bir
                U.Goster(amdFar, true);
            }
            float p = (simdi - amdFarBas) / Mathf.Max(0.1f, amdFarSure);
            bool cizildi = p < 1f && AmdFarOrguYaz(p);
            if (!cizildi)
            {
                amdFarAktif = false;
                amdFar.dolu = false;
                U.Goster(amdFar, false);
            }
            amdFar.MarkDirtyRepaint();
        }

        /// <summary>u400: geçişin p (0–1) anındaki ışık örgüsünü far katmanına yazar. Bir köşe kameranın arkasına düşerse false (çizilmez).</summary>
        bool AmdFarOrguYaz(float p)
        {
            // zarf: ilk %30'da yumuşak belirir, son %38'de yumuşak söner
            float zarf = Mathf.SmoothStep(0f, 1f, Mathf.Clamp01(p / 0.3f)) * (1f - Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(0.62f, 1f, p)));
            float guc = AmdFarGuc * zarf;
            const float ortaX = (AmdAralikX0 + AmdAralikX1) * 0.5f, yari = (AmdAralikX1 - AmdAralikX0) * 0.5f;
            float farX = ortaX - amdFarYon * Mathf.Lerp(AmdFarUzakBas, AmdFarUzakSon, p);   // farların sokaktaki yeri (y = +AmdFarSokakY)
            for (int j = 0; j < AmdFarCizim.Satir; j++)
            {
                float rr = AmdFarCizim.SatirYer[j];
                float k = rr * AmdFarDerin / AmdFarSokakY;            // ışının eşikten sonraki uzaması (fardan eşiğe olan yolun katı)
                // boyuna: eşikte yumuşak başlar, derinlikle söner
                float boyuna = Mathf.SmoothStep(0f, 1f, Mathf.Clamp01(rr / 0.08f)) * Mathf.Pow(1f - rr, 1.2f);
                for (int i = 0; i < AmdFarCizim.Sutun; i++)
                {
                    float c = AmdFarCizim.SutunYer[i];
                    float px = ortaX + c * yari;                      // ışının eşikten geçtiği nokta
                    float wx = px + (px - farX) * k, wy = -rr * AmdFarDerin;
                    // enine: ortada tam, aralığın kenar ışınlarına doğru yumuşakça sıfır (yarı gölge)
                    float a = guc * boyuna * (1f - Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(0.3f, 1f, Mathf.Abs(c))));
                    // odanın çok dışına giden köşe (maske zaten boş) görüş alanında tutulur ve söndürülür
                    if (wx < -5.5f || wx > 6f) { wx = Mathf.Clamp(wx, -5.5f, 6f); a = 0f; }
                    if (!AmcIzdusum(wx, wy, 0f, out float u, out float v, out _)) return false;
                    int ix = j * AmdFarCizim.Sutun + i;
                    amdFar.yer[ix] = new Vector2(u * amgDg, v * amgDy);
                    amdFar.alfa[ix] = a;
                }
            }
            // aralığın kendisi (dışarıdaki yol aydınlanır); yerleşimde cam yoksa çizilmez
            var cam = amdCamEl != null ? amdCamEl.a : null;
            amdFar.kapiAlfa = cam != null ? guc * AmdFarKapiGuc : 0f;
            if (cam != null)
            {
                amdFar.kapi[0] = new Vector2(cam.ax * amgDg, cam.ay * amgDy);
                amdFar.kapi[1] = new Vector2(cam.bx * amgDg, cam.by * amgDy);
                amdFar.kapi[2] = new Vector2(cam.cx * amgDg, cam.cy * amgDy);
                amdFar.kapi[3] = new Vector2(cam.dx * amgDg, cam.dy * amgDy);
            }
            else amdFar.kapi[0] = amdFar.kapi[1] = amdFar.kapi[2] = amdFar.kapi[3] = Vector2.zero;
            amdFar.tuvalG = amgDg;
            amdFar.tuvalY = amgDy;
            amdFar.dolu = true;
            return true;
        }
    }
}
