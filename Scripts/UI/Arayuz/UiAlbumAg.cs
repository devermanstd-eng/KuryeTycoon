using System;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Bir örümcek ağının tutunduğu köşe (Tools/Blender/odul_duvari.py > aglar; canli.json > aglar): x, y köşenin sahne.png'deki
    /// yeri (0–1), (ax, ay) ve (bx, by) köşenin iki kolunun ucu (köşeye göre; resmin eni / boyu kesri), m ölçek.
    /// </summary>
    [Serializable]
    public class OdcAg
    {
        public float x, y, m, ax, ay, bx, by;
        public bool Gecerli => m > 0f && (Mathf.Abs(ax) + Mathf.Abs(ay)) > 0.002f && (Mathf.Abs(bx) + Mathf.Abs(by)) > 0.002f;
    }

    /// <summary>
    /// Ödül duvarındaki örümcek ağları (UiAlbumCanli.cs'in parçası; "Odc"). Örümcek odanın köşelerine ağ kurmuş: boruyla inen
    /// borunun arası, lambanın buatı ile tavan arası, rafın dikmesinin köşesi, süpürge sapının duvara dayandığı yer (yerler
    /// betikten). Render yok; vektörle çizilir (OdcAgCizim; Painter2D). İlk sürüm köşeden açılan düzgün bir yelpazeydi (ışınlar +
    /// halkalar: çizim gibi duruyordu); şimdi ev örümceğinin gerçek köşe ağı gibi DÜZENSİZ bir yumak:
    ///  • taşıyıcı iplikler: köşenin iki kolundaki tutunma noktalarını bağlayan, köşeye ve aşağı doğru sarkan eğriler (bel
    ///    verir); tutunma noktaları kolun tam üstünde değil, biraz önünde / arkasında (ağ köşeye üç boyutlu oturur), birkaçı
    ///    çapraz geçer; köşenin dibinden / arkadaki duvardan gelen birkaç gergi ipliği daha soluk (derinlik);
    ///  • ara iplikler: komşu taşıyıcıların arasında düzensiz aralıklı, sarkık kısa bağlar; bir kısmı hiç yok (yırtık);
    ///  • sarkan kopuk iplik uçları ve toz tanecikleri;
    ///  • iplikler çok ince ve neredeyse görünmez (gri-gümüş, düşük saydamlık); ışık yalnız bazı ipliklerin kısa bir kesitinde
    ///    parlar (kesit sabit, parlaklığı yavaşça değişir) ve birkaç ara iplikte;
    ///  • hava akımıyla çok hafif salınım (tutunma noktaları sabit, ipliklerin ortası oynar).
    /// Alt tuvalde (karartmanın altında) ve saydamlığı ışıkla çarpılır: ışık kapalıyken görünmez.
    /// Düşük grafik kalitesinde ağlar durur (salınım yok, yalnız ışık değişince yeniden çizilir).
    /// </summary>
    public partial class GameUI
    {
        OdcAgCizim odcAglar;
        float odcAgSon, odcAgIsik = -1f;

        /// <summary>OdcKur'dan: ağlar alt tuvalin bütününü kaplayan tek öğede çizilir.</summary>
        void OdcAgKur(OdcYerler y)
        {
            odcAglar = null;
            odcAgIsik = -1f;
            if (y == null || y.aglar == null || y.aglar.Length == 0 || odcAlt == null) return;
            // u383: sahnedeki onur levhasının üstüne binen ağ çizilmez (UiAlbumUstSahne.cs > OdUstAglar)
            var aglar = OdUstAglar(y.aglar);
            if (aglar.Length == 0) return;
            odcAglar = new OdcAgCizim(aglar);
            odcAlt.Add(odcAglar);
        }

        /// <summary>Her adımda: ~100 ms'de bir (salınım yavaş) ya da ışık değişince yeniden çizer.</summary>
        void OdcAgYaz(float simdi, float karanlik, bool dusuk)
        {
            if (odcAglar == null) return;
            float isik = 1f - karanlik;
            bool isikDegisti = Mathf.Abs(isik - odcAgIsik) > 0.01f;
            if (!isikDegisti && (dusuk || simdi - odcAgSon < 0.1f)) return;
            odcAgSon = simdi;
            odcAgIsik = isik;
            odcAglar.isik = isik;
            odcAglar.zaman = dusuk ? 0f : simdi;
            odcAglar.MarkDirtyRepaint();
        }

        /// <summary>
        /// Bütün ağların çizimi. Öğe alt tuvali kaplar. Her ağın iplikleri kurulurken bir kez, köşenin kendi koordinatında
        /// üretilir (u: birinci kol boyunca, v: ikinci kol boyunca; 0–1) ve her çizimde tuval pikseline çevrilir (bellek ayrılmaz).
        /// </summary>
        class OdcAgCizim : VisualElement
        {
            /// <summary>1 aydınlık … 0 karanlık; zaman (sn; salınım ve parıltı).</summary>
            public float isik = 1f, zaman;

            const int TutunmaSayisi = 5, TasiyiciSayisi = 7, GergiSayisi = 4, AraEnCok = 40, SarkanSayisi = 6, TozSayisi = 14;
            static readonly Color Iplik = new Color(0.76f, 0.79f, 0.82f);   // gri-gümüş

            struct Tasiyici { public Vector2 a, b; public float cekme, sarkma, alfa, parlakYer, parlakBoy, faz; }
            struct Gergi { public Vector2 bas; public int tasiyici; public float t, alfa; }
            struct Ara { public int s1, s2; public float t1, t2, sarkma, alfa; }
            struct Sarkan { public int tasiyici; public float t, boy, kivrim; }
            struct Toz { public int tasiyici; public float t, r, alfa; }

            class Ag
            {
                public OdcAg yer;
                public readonly Tasiyici[] tasiyici = new Tasiyici[TasiyiciSayisi];
                public readonly Gergi[] gergi = new Gergi[GergiSayisi];
                public readonly Ara[] ara = new Ara[AraEnCok];
                public int araSayisi;
                public readonly Sarkan[] sarkan = new Sarkan[SarkanSayisi];
                public readonly Toz[] toz = new Toz[TozSayisi];
                // çizim sırasında: taşıyıcıların piksel uçları ve denetim noktaları
                public readonly Vector2[] p0 = new Vector2[TasiyiciSayisi], pc = new Vector2[TasiyiciSayisi], p1 = new Vector2[TasiyiciSayisi];
            }

            readonly Ag[] aglar;

            public OdcAgCizim(OdcAg[] yerler)
            {
                pickingMode = PickingMode.Ignore;
                AddToClassList("odc-ag");
                aglar = new Ag[yerler.Length];
                for (int n = 0; n < yerler.Length; n++)
                    if (yerler[n] != null && yerler[n].Gecerli) aglar[n] = Uret(yerler[n], n);
                generateVisualContent += Ciz;
            }

            /// <summary>Ağın ipliklerini üretir (ağın sırasına bağlı sabit sözde rastgele: her açılışta aynı ağ).</summary>
            static Ag Uret(OdcAg yer, int n)
            {
                var rs = new System.Random(7919 * n + 13);
                float R() => (float)rs.NextDouble();
                var ag = new Ag { yer = yer };
                var ta = new Vector2[TutunmaSayisi];
                var tb = new Vector2[TutunmaSayisi];
                // tutunma noktaları: kol boyunca düzensiz aralıklı; kolun biraz önünde / arkasında (0'dan sapma)
                for (int i = 0; i < TutunmaSayisi; i++) ta[i] = new Vector2(0.16f + 0.84f * ((i + 0.75f * R()) / TutunmaSayisi), (R() - 0.3f) * 0.07f);
                for (int i = 0; i < TutunmaSayisi; i++) tb[i] = new Vector2((R() - 0.3f) * 0.07f, 0.16f + 0.84f * ((i + 0.75f * R()) / TutunmaSayisi));
                for (int i = 0; i < TutunmaSayisi; i++)
                {
                    int j = Mathf.Clamp(i + rs.Next(3) - 1, 0, TutunmaSayisi - 1);
                    ag.tasiyici[i] = new Tasiyici
                    {
                        a = ta[i], b = tb[j], cekme = 0.10f + 0.22f * R(), sarkma = 0.03f + 0.06f * R(), alfa = 0.075f + 0.04f * R(),
                        parlakYer = 0.2f + 0.6f * R(), parlakBoy = R() < 0.7f ? 0.05f + 0.10f * R() : 0f, faz = R() * 6.28f,
                    };
                }
                // iki çapraz taşıyıcı (uzak uçtan yakın uca): yumak hissi
                ag.tasiyici[5] = new Tasiyici { a = ta[4], b = tb[1], cekme = 0.30f + 0.1f * R(), sarkma = 0.05f, alfa = 0.06f, parlakYer = 0.3f + 0.4f * R(), parlakBoy = 0.08f, faz = R() * 6.28f };
                ag.tasiyici[6] = new Tasiyici { a = ta[1], b = tb[4], cekme = 0.30f + 0.1f * R(), sarkma = 0.05f, alfa = 0.06f, parlakYer = 0.5f, parlakBoy = 0f, faz = R() * 6.28f };
                for (int k = 0; k < GergiSayisi; k++)
                    ag.gergi[k] = new Gergi { bas = new Vector2(-0.05f + 0.12f * R(), -0.05f + 0.12f * R()), tasiyici = rs.Next(TutunmaSayisi), t = 0.25f + 0.5f * R(), alfa = 0.045f + 0.02f * R() };
                for (int k = 0; k < 34 && ag.araSayisi < AraEnCok; k++)
                {
                    int s1 = rs.Next(TutunmaSayisi - 1);
                    float t = 0.06f + 0.88f * R();
                    if (R() < 0.22f) continue;   // yırtık: burada bağ yok
                    float t2 = Mathf.Clamp(t + (R() - 0.5f) * 0.14f, 0.03f, 0.97f), sark = 0.06f + 0.12f * R(), alfa = 0.03f + 0.045f * R();
                    if (R() < 0.12f) alfa += 0.10f;   // ışığı yakalayan birkaç ara iplik
                    ag.ara[ag.araSayisi++] = new Ara { s1 = s1, t1 = t, s2 = s1 + 1, t2 = t2, sarkma = sark, alfa = alfa };
                }
                for (int k = 0; k < 6 && ag.araSayisi < AraEnCok; k++)
                    ag.ara[ag.araSayisi++] = new Ara { s1 = 5 + rs.Next(2), t1 = 0.1f + 0.8f * R(), s2 = rs.Next(TutunmaSayisi), t2 = 0.1f + 0.8f * R(), sarkma = 0.10f, alfa = 0.03f + 0.03f * R() };
                for (int k = 0; k < SarkanSayisi; k++)
                    ag.sarkan[k] = new Sarkan { tasiyici = rs.Next(TasiyiciSayisi), t = 0.1f + 0.8f * R(), boy = 0.05f + 0.13f * R(), kivrim = (R() - 0.5f) * 0.5f };
                for (int k = 0; k < TozSayisi; k++)
                    ag.toz[k] = new Toz { tasiyici = rs.Next(TasiyiciSayisi), t = R(), r = 0.5f + 0.7f * R(), alfa = 0.10f + 0.14f * R() };
                return ag;
            }

            /// <summary>Taşıyıcı ipliğin (ikinci derece eğri) t'deki noktası.</summary>
            static Vector2 Nokta(Ag ag, int s, float t)
            {
                float u = 1f - t;
                return ag.p0[s] * (u * u) + ag.pc[s] * (2f * u * t) + ag.p1[s] * (t * t);
            }

            /// <summary>Toon denemesinde (UiAlbumToon.cs) iplikler lavanta, biraz daha belirgin (ince çizgide kademe yok).</summary>
            static readonly Color IplikToon = new Color(0.80f, 0.80f, 1f);
            static Color Renk(float alfa) => OdToon.Acik
                ? new Color(IplikToon.r, IplikToon.g, IplikToon.b, Mathf.Clamp01(alfa * 1.3f))
                : new Color(Iplik.r, Iplik.g, Iplik.b, Mathf.Clamp01(alfa));

            void Ciz(MeshGenerationContext mgc)
            {
                var r = contentRect;
                if (aglar == null || !(r.width > 8f) || !(r.height > 8f)) return;
                float parlak = Mathf.Pow(Mathf.Clamp01(isik), 1.3f);   // ışık kapalıyken görünmez
                if (parlak < 0.02f) return;
                var p = mgc.painter2D;
                p.lineCap = LineCap.Round;
                p.lineJoin = LineJoin.Round;
                p.lineWidth = 1f;
                for (int n = 0; n < aglar.Length; n++)
                {
                    var ag = aglar[n];
                    if (ag == null) continue;
                    var a = ag.yer;
                    Vector2 o = new Vector2(r.xMin + a.x * r.width, r.yMin + a.y * r.height);
                    Vector2 ka = new Vector2(a.ax * r.width, a.ay * r.height), kb = new Vector2(a.bx * r.width, a.by * r.height);
                    float kol = Mathf.Max(ka.magnitude, kb.magnitude);
                    if (kol < 10f) continue;
                    float genlik = Mathf.Min(1.5f, kol * 0.02f);
                    Vector2 sal = new Vector2(Mathf.Sin(zaman * 0.9f + n * 2.1f), 0.4f * Mathf.Sin(zaman * 0.6f + n * 1.3f)) * genlik;

                    // taşıyıcıların piksel noktaları (ortası köşeye çekilir, yerçekimiyle sarkar, hava akımıyla oynar)
                    for (int s = 0; s < TasiyiciSayisi; s++)
                    {
                        var t = ag.tasiyici[s];
                        Vector2 q0 = o + ka * t.a.x + kb * t.a.y, q1 = o + ka * t.b.x + kb * t.b.y;
                        Vector2 orta = (q0 + q1) * 0.5f;
                        ag.p0[s] = q0;
                        ag.p1[s] = q1;
                        ag.pc[s] = orta + (o - orta) * t.cekme + new Vector2(0f, t.sarkma * (q1 - q0).magnitude * 2f) + sal;
                    }
                    // 1) taşıyıcılar (her biri kendi saydamlığında: derinlik) ve ışığı yakalayan kesitleri
                    for (int s = 0; s < TasiyiciSayisi; s++)
                    {
                        var t = ag.tasiyici[s];
                        p.strokeColor = Renk(t.alfa * parlak);
                        p.BeginPath();
                        p.MoveTo(ag.p0[s]);
                        p.QuadraticCurveTo(ag.pc[s], ag.p1[s]);
                        p.Stroke();
                        if (t.parlakBoy <= 0f) continue;
                        float isilti = Mathf.Max(0f, Mathf.Sin(zaman * 0.5f + t.faz));
                        isilti = 0.4f + 0.6f * isilti * isilti;
                        float t0 = Mathf.Max(0f, t.parlakYer - t.parlakBoy), t1 = Mathf.Min(1f, t.parlakYer + t.parlakBoy);
                        p.strokeColor = Renk(0.32f * isilti * parlak);
                        p.BeginPath();
                        p.MoveTo(Nokta(ag, s, t0));
                        for (int k = 1; k <= 5; k++) p.LineTo(Nokta(ag, s, t0 + (t1 - t0) * k / 5f));
                        p.Stroke();
                    }
                    // 2) gergi iplikleri (köşenin dibinden / arkadan): en soluk
                    for (int k = 0; k < GergiSayisi; k++)
                    {
                        var g = ag.gergi[k];
                        Vector2 q0 = o + ka * g.bas.x + kb * g.bas.y, q1 = Nokta(ag, g.tasiyici, g.t);
                        p.strokeColor = Renk(g.alfa * parlak);
                        p.BeginPath();
                        p.MoveTo(q0);
                        p.QuadraticCurveTo((q0 + q1) * 0.5f + new Vector2(0f, 0.06f * (q1 - q0).magnitude), q1);
                        p.Stroke();
                    }
                    // 3) ara iplikler: komşu taşıyıcılar arasında sarkık kısa bağlar
                    for (int k = 0; k < ag.araSayisi; k++)
                    {
                        var w = ag.ara[k];
                        Vector2 q0 = Nokta(ag, w.s1, w.t1), q1 = Nokta(ag, w.s2, w.t2);
                        Vector2 orta = (q0 + q1) * 0.5f;
                        p.strokeColor = Renk(w.alfa * parlak);
                        p.BeginPath();
                        p.MoveTo(q0);
                        p.QuadraticCurveTo(orta + (o - orta) * 0.06f + new Vector2(0f, w.sarkma * (q1 - q0).magnitude), q1);
                        p.Stroke();
                    }
                    // 4) sarkan kopuk uçlar (hafifçe sallanır)
                    p.strokeColor = Renk(0.07f * parlak);
                    p.BeginPath();
                    for (int k = 0; k < SarkanSayisi; k++)
                    {
                        var w = ag.sarkan[k];
                        Vector2 q0 = Nokta(ag, w.tasiyici, w.t);
                        float boy = w.boy * kol;
                        float salla = Mathf.Sin(zaman * 1.3f + k * 1.7f + n) * Mathf.Min(1.2f, boy * 0.1f);
                        p.MoveTo(q0);
                        p.QuadraticCurveTo(q0 + new Vector2(w.kivrim * boy * 0.4f + salla * 0.5f, boy * 0.55f), q0 + new Vector2(w.kivrim * boy + salla, boy));
                    }
                    p.Stroke();
                    // 5) toz tanecikleri
                    for (int k = 0; k < TozSayisi; k++)
                    {
                        var w = ag.toz[k];
                        p.fillColor = Renk(w.alfa * parlak);
                        p.BeginPath();
                        p.Arc(Nokta(ag, w.tasiyici, w.t), w.r, 0f, 360f);
                        p.ClosePath();
                        p.Fill();
                    }
                }
            }
        }
    }
}
