using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Kurulum sahnesinde askıdaki montun sallanışı (u248). Eskiden 5 hazır kare (en çok 1,8°, 22 fps) oynuyordu: yavaş, kesik ve
    /// yapay görünüyordu; mont kımıldarken duvardaki gölgesi de yerinde kalıyordu. Artık render gerekmez: montun bölgesi
    /// sahne resminden bir AĞ (mesh) olarak çizilir ve bükülür:
    ///  • İçeride (montun çevresi; yerlesim.json > etkilesimler > mont > x0..y1, sıcak nokta) her nokta askının kancası
    ///    (cx, cy; eski yerleşimde kutudan kestirilir) çevresinde döner. Dönme açısı aşağı doğru artar: üst gövde açısı + etek
    ///    payı × (yükseklik oranı)²: etek gövdeden biraz geç kalır, kumaş gibi dalgalanır.
    ///  • Dışarıdaki ince kuşakta (solda duvara düşen gölge, sağda kask kayışının ucu, altta süpürgelik) etki yumuşakça
    ///    sıfıra iner; kuşağın dış kenarı hiç kımıldamaz: ağ sahneye dikişsiz oturur. Render'daki gölge montun hemen yanında
    ///    durduğu için montla birlikte, kuşakta da biraz GECİKEREK (yavaşlatılmış açıyla) kayar: duvara düşen gölge gibi.
    ///  • Montun yanındaki KASK (kendi kancasında) kımıldamaz (u249; önceden montla birlikte sallanıyordu): kask_yama.json'daki
    ///    "tutma" ızgarası kaskın bölgesinde bükülmeyi bastırır (montun pikselleri hariç; kenarı yumuşak) ve mont sallanırken
    ///    kask_yama.png (kask + kayışları + duvardaki gölgesi, sahne.png'den; montun pikselleri saydam) ağın üstüne sabit çizilir.
    ///    İkisini Tools/Blender/kurulum_kask_yama.py üretir (render gerekmez; sahne yeniden render edilince yeniden çalıştırılır).
    ///    Dosyalar yoksa kask eskisi gibi ağla bükülür.
    ///  • Aynı bükülme şirket rengi katmanlarına (katman_ana / katman_ikincil, aynı renk tonuyla) ve göğüsteki baskılara
    ///    (şirket adı, altındaki satır) uygulanır. Mont durunca ağ gizlenir: sahne render'daki hâliyle (bayt bayt) görünür.
    /// Fizik (GameUI.KeMontYaz): sönümlü sarkaç (θ'' = −ω²·sin θ − (2/τ)·θ' + itiş), ~1 Hz, genlik ~0,8 sn'de 1/e; tıklama
    /// ~0,06 sn süren hızlı bir itiş (ilk uç ~0,25 sn'de, ~2,5–3°); etek ikinci, daha hızlı ve sönümlü bir yay: gövdenin ivmesiyle ters
    /// yönde sürüklenir. Tıklanan yanın tersine sallanır; fare üstüne gelince çok hafif kıpırdar (sessiz).
    /// Toon ve klasik görünümde aynı (ağ tuvalin içinde: toon fırça filtresi ağa da uygulanır).
    /// KATMANLI KİP (u250; tercih edilen): yukarıdaki sahne-eğme duvarı, süpürgeliği ve zemini de büküyordu ("duvara basılmış
    /// resim"). Render'da montun ayrı katmanı varsa (Kurye Tycoon > Blender > Kurulum sahnesi: yalnız mont katmanı; yerlesim.json
    /// > montKatman) montsuz arka plan sabit durur, yalnız mont (ve şirket rengi parçaları, göğüs baskıları) kanca çevresinde
    /// döner ve eteği bükülür; duvardaki gölgesi gecikmeli döner; kask en üstte sabit (KeMontKatmanKur). Yoksa sahne-eğme.
    /// </summary>
    public class KeMontAg : VisualElement
    {
        /// <summary>Bükülen bir resim: dokusu, sahnedeki yeri (0–1) ve boyası (şirket rengi; sahne için beyaz).</summary>
        public class Katman
        {
            public Texture2D doku; public float x0, y0, x1, y1; public Color renk = Color.white;
            /// <summary>Şirket rengi: -1 boyanmaz, 0 ana, 1 ikincil (GameUI.KeMontBoya).</summary>
            public int boya = -1;
            /// <summary>Gecikmeli açıyla döner (montun duvardaki gölgesi; yalnız katmanlı kipte).</summary>
            public bool gecikmeli;
        }

        /// <summary>
        /// Katmanlı kip (u250): katmanlar montun kendi saydam resimleri (mont_golge / mont_katman / _ana / _ikincil); bölgenin her
        /// noktası tam döner (kuşak ve tutma yok), arkadaki duvar hiç bükülmez (mont_arka sabit, ayrı öğe).
        /// </summary>
        public bool tam;

        /// <summary>[0] sahne (tam resim), sonra boyanan katmanlar (yerlesim.json > katmanlar).</summary>
        public readonly List<Katman> katmanlar = new List<Katman>();
        /// <summary>Öğenin (bükülen alanın) sahnedeki yeri (0–1).</summary>
        public float rx0, ry0, rx1, ry1;
        /// <summary>Kanca (dönme noktası, 0–1).</summary>
        public Vector2 kanca;
        /// <summary>Etkinin sınırları (0–1; x: sol / sağ, y: üst / alt): "ic"te tam, "dis"ta sıfır, arada yumuşak geçiş.</summary>
        public float solDis, solIc, sagIc, sagDis, ustDis, ustIc, altIc, altDis;
        /// <summary>Gövdenin açısı, eteğin ek açısı ve kuşaktaki (gölge) gecikmeli kopyaları (radyan; artı: etek sağa).</summary>
        public float aci, bukum, gecAci, gecBukum;

        /// <summary>Bükülmeyi bastıran bölge (kask; KsMontOnu): 0–1 ızgara, null: yok.</summary>
        public KsMontOnu tutma;

        /// <summary>Tutma ızgarasının (u, v) noktasındaki değeri (hücre ortalarından doğrusal; bölge dışında 0).</summary>
        float Tut(float u, float v)
        {
            var t = tutma;
            if (t == null || u < t.x0 || u > t.x1 || v < t.y0 || v > t.y1) return 0f;
            float fx = (u - t.x0) / (t.x1 - t.x0) * t.nx - 0.5f, fy = (v - t.y0) / (t.y1 - t.y0) * t.ny - 0.5f;
            int ix = Mathf.Clamp(Mathf.FloorToInt(fx), 0, t.nx - 1), iy = Mathf.Clamp(Mathf.FloorToInt(fy), 0, t.ny - 1);
            int ix1 = Mathf.Min(ix + 1, t.nx - 1), iy1 = Mathf.Min(iy + 1, t.ny - 1);
            float tx = Mathf.Clamp01(fx - ix), ty = Mathf.Clamp01(fy - iy);
            float a = Mathf.Lerp(t.tutma[iy * t.nx + ix], t.tutma[iy * t.nx + ix1], tx);
            float b = Mathf.Lerp(t.tutma[iy1 * t.nx + ix], t.tutma[iy1 * t.nx + ix1], tx);
            return Mathf.Clamp01(Mathf.Lerp(a, b, ty));
        }

        /// <summary>Ağın bölmeleri (yatay, dikey).</summary>
        const int NX = 26, NY = 28;
        readonly List<Vertex> kv = new List<Vertex>((NX + 1) * (NY + 1));
        readonly List<ushort> ki = new List<ushort>(NX * NY * 6);

        public KeMontAg()
        {
            pickingMode = PickingMode.Ignore;
            style.position = Position.Absolute;
            generateVisualContent += Ciz;
        }

        public void Yenile() => MarkDirtyRepaint();

        /// <summary>a'da 0, b'de 1 (a &gt; b olabilir), arası yumuşak (smoothstep).</summary>
        static float Gecis(float a, float b, float x)
        {
            if (Mathf.Abs(b - a) < 1e-6f) return x >= b ? 1f : 0f;
            float t = Mathf.Clamp01((x - a) / (b - a));
            return t * t * (3f - 2f * t);
        }

        /// <summary>
        /// Sahnedeki (u, v) noktasının (0–1) büküldükten sonraki yeri (tuvalde px; dg, dy tuvalin boyu) ve o noktadaki dönme açısı
        /// (radyan; baskıların yön vektörleri de bununla döner).
        /// </summary>
        public Vector2 Bukulmus(float u, float v, float dg, float dy, out float donme, bool gecikmeli = false)
        {
            float s = Mathf.Clamp01((v - kanca.y) / Mathf.Max(1e-4f, altIc - kanca.y));
            float simdi = aci + bukum * s * s, gec = gecAci + gecBukum * s * s;
            if (tam)
                donme = gecikmeli ? gec : simdi;                // katmanlı: her nokta tam döner (gölge gecikmeli)
            else
            {
                float w = Gecis(solDis, solIc, u) * Gecis(sagDis, sagIc, u) * Gecis(ustDis, ustIc, v) * Gecis(altDis, altIc, v);
                if (w > 0f && tutma != null) w *= 1f - Tut(u, v);   // kask kımıldamaz
                donme = w * (w * simdi + (1f - w) * gec);
            }
            float px = kanca.x * dg, py = kanca.y * dy;
            float x = u * dg - px, y = v * dy - py;
            float c = Mathf.Cos(donme), sn = Mathf.Sin(donme);
            // artı açı: aşağıdaki nokta sağa gider (ekranda y aşağı)
            return new Vector2(px + x * c + y * sn, py - x * sn + y * c);
        }

        /// <summary>Bir vektörü (px) Bukulmus'un açısıyla döndürür.</summary>
        public static Vector2 Dondur(Vector2 a, float donme)
        {
            float c = Mathf.Cos(donme), sn = Mathf.Sin(donme);
            return new Vector2(a.x * c + a.y * sn, -a.x * sn + a.y * c);
        }

        void Ciz(MeshGenerationContext mgc)
        {
            var r = contentRect;
            if (float.IsNaN(r.width) || float.IsNaN(r.height) || r.width < 2f || r.height < 2f) return;
            if (rx1 - rx0 < 1e-4f || ry1 - ry0 < 1e-4f) return;
            float dg = r.width / (rx1 - rx0), dy = r.height / (ry1 - ry0);
            float ox = rx0 * dg, oy = ry0 * dy;
            foreach (var k in katmanlar)
            {
                if (k == null || k.doku == null || k.x1 - k.x0 < 1e-5f || k.y1 - k.y0 < 1e-5f) continue;
                // katmanın bükülen alanla kesişimi: ağ yalnız orada (katman dokusunun dışını örneklemesin)
                float ax0 = Mathf.Max(rx0, k.x0), ay0 = Mathf.Max(ry0, k.y0), ax1 = Mathf.Min(rx1, k.x1), ay1 = Mathf.Min(ry1, k.y1);
                if (ax1 - ax0 < 1e-5f || ay1 - ay0 < 1e-5f) continue;
                kv.Clear();
                ki.Clear();
                var renk = (Color32)k.renk;
                for (int j = 0; j <= NY; j++)
                {
                    float v = Mathf.Lerp(ay0, ay1, j / (float)NY);
                    for (int i = 0; i <= NX; i++)
                    {
                        float u = Mathf.Lerp(ax0, ax1, i / (float)NX);
                        var p = Bukulmus(u, v, dg, dy, out _, k.gecikmeli);
                        kv.Add(new Vertex
                        {
                            position = new Vector3(p.x - ox, p.y - oy, Vertex.nearZ),
                            tint = renk,
                            uv = new Vector2((u - k.x0) / (k.x1 - k.x0), 1f - (v - k.y0) / (k.y1 - k.y0)),   // dokunun üst satırı resmin üstü
                        });
                    }
                }
                for (int j = 0; j < NY; j++)
                    for (int i = 0; i < NX; i++)
                    {
                        int a0 = j * (NX + 1) + i, b0 = a0 + NX + 1;
                        // ekranda saat yönü (y aşağı): sol üst, sağ üst, sağ alt / sol üst, sağ alt, sol alt
                        ki.Add((ushort)a0); ki.Add((ushort)(a0 + 1)); ki.Add((ushort)(b0 + 1));
                        ki.Add((ushort)a0); ki.Add((ushort)(b0 + 1)); ki.Add((ushort)b0);
                    }
                var md = mgc.Allocate(kv.Count, ki.Count, k.doku);
                var bolge = md.uvRegion;   // doku atlasa konduysa uv'ler onun bölgesine
                for (int i = 0; i < kv.Count; i++)
                {
                    var x = kv[i];
                    x.uv = new Vector2(bolge.x + x.uv.x * bolge.width, bolge.y + x.uv.y * bolge.height);
                    md.SetNextVertex(x);
                }
                for (int i = 0; i < ki.Count; i++) md.SetNextIndex(ki[i]);
            }
            kv.Clear();
            ki.Clear();
        }
    }

    /// <summary>
    /// Montun önünde / yanında sabit kalan nesne (kask): Resources/UI/Kurulum(Toon)/kask_yama.json (Tools/Blender/kurulum_kask_yama.py).
    /// x0..y1: kask_yama.png'nin sahnedeki yeri (0–1); tutma: nx × ny ızgara (üstten aşağı, soldan sağa; 0–1), ağın bükülmesi bu
    /// oranda bastırılır.
    /// </summary>
    [System.Serializable]
    public class KsMontOnu
    {
        public float x0, y0, x1, y1;
        public int nx, ny;
        public float[] tutma;

        public bool Gecerli => x1 > x0 && y1 > y0 && nx > 0 && ny > 0 && tutma != null && tutma.Length >= nx * ny;

        /// <summary>&lt;onek&gt;kask_yama.json'ı okur; yoksa ya da bozuksa null.</summary>
        public static KsMontOnu Yukle(string onek)
        {
            var ta = Resources.Load<TextAsset>(onek + "kask_yama");
            if (ta == null) return null;
            try
            {
                var k = JsonUtility.FromJson<KsMontOnu>(ta.text);
                return k != null && k.Gecerli ? k : null;
            }
            catch (System.Exception ex)
            {
                Debug.LogWarning("Kurulum sahnesi: kask_yama.json okunamadı: " + ex.Message);   // dil:yok
                return null;
            }
        }
    }

    /// <summary>
    /// Montun ayrı katmanının yeri (u250; yerlesim.json > montKatman; Tools/Blender/kurulum_sahne.py > mk_uret yazar): bütün
    /// mont_* dosyalarının sahnedeki ortak dikdörtgeni (0–1), askı kancası (kx, ky) ve hangi dosyaların yazıldığı.
    /// </summary>
    [System.Serializable]
    public class KsMontKatman
    {
        public float x0, y0, x1, y1, kx, ky;
        public bool ana, ikincil, kask, golge;
        /// <summary>u358: kaskın kabuğu şirket ana rengi: mont_kask_ana / _ikincil (kaskın boyanan parçaları) ve mont_arka_ana /
        /// _ikincil (montsuz arkada görünen boyanan parçalar) var mı. Eski yerlesim.json'da yok (false: kask boyanmaz).</summary>
        public bool kask_ana, kask_ikincil, arka_ana, arka_ikincil;
        public bool Gecerli => x1 > x0 && y1 > y0;
    }

    public partial class GameUI
    {
        /// <summary>Askıdaki montun durumu (KeDurum.mont): ağ, gövde açısı / hızı, etek payı / hızı, gecikmeli kopyalar, itiş.</summary>
        class KeMont
        {
            public KeMontAg ag;
            /// <summary>Kaskın sabit yaması (ağın üstünde; eski yol: kask_yama.png, yalnız sallanırken; katmanlı: mont_kask.png, hep). Yoksa null.</summary>
            public VisualElement kask;
            /// <summary>Katmanlı kip (u250): montsuz arka plan öğesi; ağ, arka ve kask hep görünür.</summary>
            public VisualElement arka;
            public bool katmanli;
            public float aci, hiz, bukum, bukumHiz, gecAci, gecBukum;
            /// <summary>Süren itişin kalan süresi (sn) ve ivmesi (rad/sn²).</summary>
            public float itisKalan, itisIvme;
            public float sonZaman, sonDokunma = -99f, sonSes = -99f;
            public bool oynuyor;
            /// <summary>Baskıların (göğüsteki ad, alt satır) bükülmüş dörtgenleri; KeDurum.yazilar ile aynı sırada.</summary>
            public List<KsDortgen> dortgen;
            /// <summary>u358: ağın dışındaki boyanan öğeler (kask ve arka katmanının şirket rengi çocukları); KeMontBoya boyar.</summary>
            public readonly List<KeBoyali> boyali = new List<KeBoyali>();
        }

        /// <summary>u358: şirket rengine boyanan katman öğesi (0 ana, 1 ikincil).</summary>
        class KeBoyali { public VisualElement el; public int boya; }

        /// <summary>u358: kaskın en üstteki öğesi (kask katmanı; yoksa null): kaskın yanındaki şirket adı bunun hemen üstüne konur
        /// (UiKurulumSahne.cs > KsKokKur).</summary>
        VisualElement keKaskUst;

        /// <summary>
        /// u358: bir katman öğesinin içine (aynı yer ve boy) şirket rengine boyanan çocuk: gri ışıklı doku × renk (KsTon). Kask
        /// artık şirketin ana renginde; montun üstüne çizilen kask yaması / katmanı ve montsuz arka sahneden (boyanmamış) kesildiği
        /// için boyanan parçaları ayrıca üstüne konur. Doku yoksa bir şey eklenmez.
        /// </summary>
        void KeBoyaliEkle(VisualElement ust, Texture2D doku, int boya, List<KeBoyali> liste)
        {
            if (ust == null || doku == null) return;
            var e = U.Gecirgen(ust, "ks-katman");
            e.style.backgroundImage = new StyleBackground(doku);
            e.style.left = 0f;
            e.style.top = 0f;
            e.style.width = Length.Percent(100f);
            e.style.height = Length.Percent(100f);
            e.style.unityBackgroundImageTintColor = KsTon(boya == 1 ? secondary : primary);
            liste.Add(new KeBoyali { el = e, boya = boya });
        }

        /// <summary>
        /// Mont sarkacı: frekans (Hz), sönüm süresi (sn: genlik bu sürede 1/e), tıklamanın verdiği açısal hız (rad/sn; ilk uç
        /// ≈ hız / ω × 0,74 ≈ 2,8°), itişin süresi (sn), gövde açısının sınırı (rad, ~3,4°). Etek: frekans, sönüm oranı, gövde
        /// ivmesinden sürüklenme kazancı, sınırı (rad, ~1,1°). Gölge kuşağının gecikmesi (sn). Fareyle değmenin gücü (tıklamaya
        /// oranla) ve en sık aralığı (sn). Gövde + etek en çok ~4,6°: kuşaklar bu kaymayı katlanmadan taşır (KeMontKur; daha büyük
        /// açıda alt köşelerde ağ katlanır: sınırları büyütmeden önce kuşakları genişlet).
        /// </summary>
        const float KeMontFrekans = 1.05f, KeMontSonum = 0.8f, KeMontItme = 0.44f, KeMontItmeSn = 0.06f, KeMontEnCok = 0.06f,
                    KeMontEtekFrekans = 2.4f, KeMontEtekSonum = 0.35f, KeMontEtekKazanc = 0.55f, KeMontEtekEnCok = 0.02f,
                    KeMontGolgeGecikme = 0.07f, KeMontDokunma = 0.28f, KeMontDokunmaAra = 0.8f;

        /// <summary>Kare yerine ağla sallanan etkileşim (askıdaki mont).</summary>
        static bool KeMontMi(KsEtkilesim e) => e != null && e.kod == "mont" && e.tur == "dizi";

        /// <summary>KeKur'dan: montun ağını kurar (gizli). Sahne dokusu yoksa null (o zaman eski kareler oynar).</summary>
        KeMont KeMontKur(KsEtkilesim e)
        {
            if (ksTuval == null || ksDoku == null || e.x1 <= e.x0 || e.y1 <= e.y0) return null;
            // u250: render'da montun ayrı katmanı varsa (yerlesim.json > montKatman) duvar hiç bükülmez; yoksa sahneyi eğen eski yol
            var katmanli = KeMontKatmanKur(e);
            if (katmanli != null) return katmanli;
            float hm = e.y1 - e.y0;                                         // montun boyu (resmin yüksekliğine oranla)
            float hx = hm * ksDoku.height / Mathf.Max(1f, ksDoku.width);    // aynı uzunluk yatayda (resmin genişliğine oranla)
            var ag = new KeMontAg();
            // kanca: yerleşimde varsa (u248 ve sonrası) o; yoksa sıcak noktadan (u247 render'ındaki kancanın yeri)
            ag.kanca = e.cx > 0f && e.cy > 0f ? new Vector2(e.cx, e.cy) : new Vector2(e.x0 + 0.4902f * (e.x1 - e.x0), e.y0 + 0.0242f * hm);
            // sınırlar (1080 px'lik resimde: mont ~270 px boyunda): solda gölge dahil tam, ~38 px'te söner; sağda kolun kenarına
            // kadar tam, ~37 px'te söner (lamba yamasının boş kenarına taşar, altında kalır); üstte askı çıtasının altından
            // omuzlara doğru başlar (çıta ve anahtarlık kımıldamaz); altta kol ağızlarının biraz üstünden ~8 px altına kadar söner
            // (bisikletin gidonuna değmez). Kuşak genişlikleri ~4,6°'lik kaymanın ağı katlamayacağı kadar.
            ag.solIc = e.x0;
            ag.solDis = e.x0 - 0.14f * hx;
            ag.sagIc = e.x1 - 0.02f * hx;
            ag.sagDis = e.x1 + 0.12f * hx;
            ag.ustDis = ag.kanca.y + 0.06f * hm;
            ag.ustIc = ag.kanca.y + 0.17f * hm;
            ag.altIc = e.y1 - 0.05f * hm;
            ag.altDis = e.y1 + 0.03f * hm;
            ag.rx0 = Mathf.Clamp01(ag.solDis);
            ag.rx1 = Mathf.Clamp01(ag.sagDis);
            ag.ry0 = Mathf.Clamp01(ag.ustDis);
            ag.ry1 = Mathf.Clamp01(ag.altDis);
            if (ag.rx1 - ag.rx0 < 1e-3f || ag.ry1 - ag.ry0 < 1e-3f) return null;
            ag.katmanlar.Add(new KeMontAg.Katman { doku = ksDoku, x0 = 0f, y0 = 0f, x1 = 1f, y1 = 1f });
            if (ksYer != null && ksYer.katmanlar != null)
                foreach (var k in ksYer.katmanlar)
                {
                    if (k == null || k.x1 <= k.x0 || k.y1 <= k.y0) continue;
                    var kd = KurulumSahneGorselleri.Katman(k.kod);
                    if (kd == null) continue;
                    // renk: 0 ana / 1 ikincil (şirket rengi değişince KeMontBoya yeniler)
                    ag.katmanlar.Add(new KeMontAg.Katman { doku = kd, x0 = k.x0, y0 = k.y0, x1 = k.x1, y1 = k.y1, boya = k.renk == 1 ? 1 : 0,
                                                           renk = KsTon(k.renk == 1 ? secondary : primary) });
                }
            ksTuval.Add(ag);
            KsYuzdeYer(ag, ag.rx0, ag.ry0, ag.rx1, ag.ry1);
            U.Goster(ag, false);
            var m = new KeMont { ag = ag, sonZaman = Time.unscaledTime };
            // kask (u249): bükülmez; sabit yaması ağın hemen üstünde (sonra kurulan lamba yamasının altında)
            string onek = KurulumSahneGorselleri.Onek;
            var onu = KsMontOnu.Yukle(onek);
            var kaskDoku = onu != null ? Resources.Load<Texture2D>(onek + "kask_yama") : null;
            if (onu != null && kaskDoku != null)
            {
                ag.tutma = onu;
                m.kask = U.Gecirgen(ksTuval, "ks-katman");   // ks-katman: stretch-to-fill; boyanmaz (tint beyaz)
                m.kask.style.backgroundImage = new StyleBackground(kaskDoku);
                KsYuzdeYer(m.kask, onu.x0, onu.y0, onu.x1, onu.y1);
                // u358: kabuk şirket rengi (kurulum_kask_yama.py > kask_yama_ana / _ikincil; yoksa kask yaması boyanmadan kalır)
                KeBoyaliEkle(m.kask, Resources.Load<Texture2D>(onek + "kask_yama_ana"), 0, m.boyali);
                KeBoyaliEkle(m.kask, Resources.Load<Texture2D>(onek + "kask_yama_ikincil"), 1, m.boyali);
                U.Goster(m.kask, false);
                keKaskUst = m.kask;
            }
            return m;
        }

        /// <summary>
        /// Katmanlı kip (u250; Tools/Blender/kurulum_sahne.py > "mont katmani"): montSUZ arka plan (mont_arka.png) sabit bir öğe;
        /// ağın katmanları montun duvardaki gölgesi (mont_golge, gecikmeli), montun kendisi (mont_katman) ve boyanan parçaları
        /// (_ana / _ikincil); en üstte kask (mont_kask.png; montun önünde kaldığı yer saydam). Hepsi aynı dikdörtgende. Ağ ve arka
        /// hep görünür (dururken de: açı 0'da resim render'ın aynısı; başlarken / dururken geçiş sıçraması olmaz). Dosyalar ya da
        /// yerleşim kaydı yoksa null (eski yol).
        /// </summary>
        KeMont KeMontKatmanKur(KsEtkilesim e)
        {
            var mk = ksYer != null ? ksYer.montKatman : null;
            if (mk == null || !mk.Gecerli) return null;
            string onek = KurulumSahneGorselleri.Onek;
            var montDoku = Resources.Load<Texture2D>(onek + "mont_katman");
            var arkaDoku = Resources.Load<Texture2D>(onek + "mont_arka");
            if (montDoku == null || arkaDoku == null) return null;
            var golgeDoku = mk.golge ? Resources.Load<Texture2D>(onek + "mont_golge") : null;
            var anaDoku = mk.ana ? Resources.Load<Texture2D>(onek + "mont_katman_ana") : null;
            var ikiDoku = mk.ikincil ? Resources.Load<Texture2D>(onek + "mont_katman_ikincil") : null;
            var kaskDoku = mk.kask ? Resources.Load<Texture2D>(onek + "mont_kask") : null;

            var arka = U.Gecirgen(ksTuval, "ks-katman");   // ks-katman: stretch-to-fill; boyanmaz (tint beyaz)
            arka.style.backgroundImage = new StyleBackground(arkaDoku);
            KsYuzdeYer(arka, mk.x0, mk.y0, mk.x1, mk.y1);

            var ag = new KeMontAg { tam = true };
            float hm = e.y1 - e.y0;
            ag.kanca = mk.kx > 0f && mk.ky > 0f ? new Vector2(mk.kx, mk.ky)
                     : e.cx > 0f && e.cy > 0f ? new Vector2(e.cx, e.cy) : new Vector2(e.x0 + 0.4902f * (e.x1 - e.x0), e.y0 + 0.0242f * hm);
            ag.altIc = e.y1 - 0.05f * hm;                  // etek payının ölçüsü (aşağı doğru artan bükülme: s = 1 burada)
            ag.rx0 = mk.x0; ag.ry0 = mk.y0; ag.rx1 = mk.x1; ag.ry1 = mk.y1;
            void KatmanEkle(Texture2D t, int boya, bool gec)
            {
                if (t == null) return;
                ag.katmanlar.Add(new KeMontAg.Katman
                {
                    doku = t, x0 = mk.x0, y0 = mk.y0, x1 = mk.x1, y1 = mk.y1, boya = boya, gecikmeli = gec,
                    renk = boya == 1 ? KsTon(secondary) : boya == 0 ? KsTon(primary) : Color.white,
                });
            }
            KatmanEkle(golgeDoku, -1, true);
            KatmanEkle(montDoku, -1, false);
            KatmanEkle(anaDoku, 0, false);
            KatmanEkle(ikiDoku, 1, false);
            ksTuval.Add(ag);
            KsYuzdeYer(ag, ag.rx0, ag.ry0, ag.rx1, ag.ry1);
            var m = new KeMont { ag = ag, arka = arka, katmanli = true, sonZaman = Time.unscaledTime };
            // u358: montsuz arkada görünen boyanan parçalar (montun arkasında kalan kask kabuğu: mont sallanınca açılır)
            if (mk.arka_ana) KeBoyaliEkle(arka, Resources.Load<Texture2D>(onek + "mont_arka_ana"), 0, m.boyali);
            if (mk.arka_ikincil) KeBoyaliEkle(arka, Resources.Load<Texture2D>(onek + "mont_arka_ikincil"), 1, m.boyali);
            if (kaskDoku != null)
            {
                m.kask = U.Gecirgen(ksTuval, "ks-katman");
                m.kask.style.backgroundImage = new StyleBackground(kaskDoku);
                KsYuzdeYer(m.kask, mk.x0, mk.y0, mk.x1, mk.y1);
                // u358: kaskın kabuğu şirket ana rengi (mont_kask_ana / _ikincil, kask katmanıyla aynı dikdörtgen)
                if (mk.kask_ana) KeBoyaliEkle(m.kask, Resources.Load<Texture2D>(onek + "mont_kask_ana"), 0, m.boyali);
                if (mk.kask_ikincil) KeBoyaliEkle(m.kask, Resources.Load<Texture2D>(onek + "mont_kask_ikincil"), 1, m.boyali);
                keKaskUst = m.kask;
            }
            ag.Yenile();
            return m;
        }

        /// <summary>Ağdaki boyanan katmanların rengi (KeYaz'dan, renk değişince): katman öğeleriyle aynı ton (KsTon).</summary>
        void KeMontBoya(KeMont m)
        {
            if (m == null || m.ag == null) return;
            foreach (var k in m.ag.katmanlar)
                if (k != null && k.boya >= 0) k.renk = KsTon(k.boya == 1 ? secondary : primary);
            foreach (var b in m.boyali)
                if (b != null && b.el != null) b.el.style.unityBackgroundImageTintColor = KsTon(b.boya == 1 ? secondary : primary);
            m.ag.Yenile();
        }

        /// <summary>
        /// Monta itiş: yon +1 etek sağa, −1 sola; guc: tıklamaya oranla (fareyle değme ~0,28). Süren salınımın üstüne biner.
        /// </summary>
        void KeMontIt(KeMont m, float yon, float guc)
        {
            if (m == null || m.ag == null) return;
            float dv = yon * guc * KeMontItme * UnityEngine.Random.Range(0.85f, 1.15f);
            if (m.itisKalan > 0f)
                m.hiz += dv;                                  // itiş sürerken yeni tık: hemen hıza
            else
            {
                m.itisKalan = KeMontItmeSn;
                m.itisIvme = dv / KeMontItmeSn;
            }
            if (!m.oynuyor) m.sonZaman = Time.unscaledTime;
            m.oynuyor = true;
        }

        /// <summary>
        /// Montun sıcak noktasına tıklandı (yer: tıklamanın alandaki yatay yeri, 0 sol – 1 sağ): tıklanan yanın tersine itilir
        /// (ortaya yakınsa rastgele). Hışırtı en çok 0,25 sn'de bir.
        /// </summary>
        void KeMontTikla(KeDurum d, float yer)
        {
            var m = d.mont;
            float simdi = Time.unscaledTime;
            if (simdi - m.sonSes > 0.25f)
            {
                KurulumSesleri.Cal(d.e.ses);
                m.sonSes = simdi;
            }
            float yon = yer < 0.42f ? 1f : yer > 0.58f ? -1f : (UnityEngine.Random.value < 0.5f ? -1f : 1f);
            KeMontIt(m, yon, 1f);
        }

        /// <summary>Fare montun üstüne geldi (yer: girdiği yatay yer, 0–1): girdiği yandan hafifçe itilir (sessiz, seyrek).</summary>
        void KeMontDokun(KeDurum d, float yer)
        {
            var m = d.mont;
            float simdi = Time.unscaledTime;
            if (m == null || simdi - m.sonDokunma < KeMontDokunmaAra) return;
            m.sonDokunma = simdi;
            KeMontIt(m, yer < 0.5f ? 1f : -1f, KeMontDokunma);
        }

        /// <summary>
        /// KeYaz'dan her kare: sarkacı ilerletir (en çok 1/240 sn'lik alt adımlar), ağı ve baskıları büker. Durulunca (açı ve hız
        /// çok küçük) her şey sıfırlanır, ağ gizlenir, baskılar taban yerine döner.
        /// </summary>
        void KeMontYaz(KeDurum d, float simdi)
        {
            var m = d.mont;
            if (m == null || m.ag == null) return;
            float dt = Mathf.Clamp(simdi - m.sonZaman, 0f, 0.1f);
            m.sonZaman = simdi;
            // sallanırken sıcak noktanın parıltısı söner (montun renklerini soldurmasın; Kurulum3D.uss .ke-mont.salliyor)
            if (d.sicak != null) d.sicak.EnableInClassList("salliyor", m.oynuyor);
            if (!m.oynuyor)
            {
                if (!m.katmanli) { U.Goster(m.ag, false); if (m.kask != null) U.Goster(m.kask, false); }
                return;
            }
            float w1 = 2f * Mathf.PI * KeMontFrekans, w2 = 2f * Mathf.PI * KeMontEtekFrekans;
            float gHiz = 2f * KeMontEnCok * w1;                // açısal hızın sınırı (art arda tıklamada sınırsız büyümesin)
            int adim = Mathf.Max(1, Mathf.CeilToInt(dt * 240f));
            float h = dt / adim;
            for (int i = 0; i < adim; i++)
            {
                float itme = 0f;
                if (m.itisKalan > 0f && h > 0f)
                {
                    float hh = Mathf.Min(h, m.itisKalan);
                    itme = m.itisIvme * hh / h;
                    m.itisKalan -= hh;
                }
                float ivme = -w1 * w1 * Mathf.Sin(m.aci) - 2f / KeMontSonum * m.hiz + itme;
                m.hiz = Mathf.Clamp(m.hiz + ivme * h, -gHiz, gHiz);
                m.aci += m.hiz * h;
                if (Mathf.Abs(m.aci) > KeMontEnCok)
                {
                    m.aci = Mathf.Sign(m.aci) * KeMontEnCok;
                    if (m.hiz * m.aci > 0f) m.hiz *= 0.3f;        // sınıra yumuşakça dayanır, geri döner
                }
                // etek: kendi yayı + gövdenin ivmesinden ters yönde sürüklenme (gövde hızlanınca etek geride kalır)
                float bIvme = -w2 * w2 * m.bukum - 2f * KeMontEtekSonum * w2 * m.bukumHiz - KeMontEtekKazanc * ivme;
                m.bukumHiz += bIvme * h;
                m.bukum = Mathf.Clamp(m.bukum + m.bukumHiz * h, -KeMontEtekEnCok, KeMontEtekEnCok);
                float g = 1f - Mathf.Exp(-h / KeMontGolgeGecikme);
                m.gecAci += (m.aci - m.gecAci) * g;
                m.gecBukum += (m.bukum - m.gecBukum) * g;
            }
            bool durdu = m.itisKalan <= 0f && Mathf.Abs(m.aci) < 0.0004f && Mathf.Abs(m.hiz) < 0.004f
                         && Mathf.Abs(m.bukum) < 0.0004f && Mathf.Abs(m.bukumHiz) < 0.01f
                         && Mathf.Abs(m.gecAci) < 0.0004f && Mathf.Abs(m.gecBukum) < 0.0004f;
            if (durdu)
            {
                m.aci = m.hiz = m.bukum = m.bukumHiz = m.gecAci = m.gecBukum = 0f;
                m.oynuyor = false;
                if (m.katmanli)
                {
                    // katmanlı: ağ yerinde kalır (açı 0: render'daki duruş)
                    m.ag.aci = m.ag.bukum = m.ag.gecAci = m.ag.gecBukum = 0f;
                    m.ag.Yenile();
                }
                else
                {
                    U.Goster(m.ag, false);
                    if (m.kask != null) U.Goster(m.kask, false);
                }
                KeMontYazilar(d, false);
                return;
            }
            m.ag.aci = m.aci;
            m.ag.bukum = m.bukum;
            m.ag.gecAci = m.gecAci;
            m.ag.gecBukum = m.gecBukum;
            U.Goster(m.ag, true);
            if (m.kask != null) U.Goster(m.kask, true);
            m.ag.Yenile();
            KeMontYazilar(d, true);
        }

        /// <summary>Göğüsteki baskıları (şirket adı, alt satır) ağla aynı bükülmeye oturtur; oynamıyorsa taban yerine.</summary>
        void KeMontYazilar(KeDurum d, bool oynuyor)
        {
            var m = d.mont;
            if (d.yazilar == null || m == null || m.ag == null) return;
            float dg = ksTuvalG, dy = ksTuvalY;
            if (dg < 1f || dy < 1f) return;
            if (m.dortgen == null) m.dortgen = new List<KsDortgen>();
            while (m.dortgen.Count < d.yazilar.Count) m.dortgen.Add(new KsDortgen());
            for (int i = 0; i < d.yazilar.Count; i++)
            {
                var b = d.yazilar[i];
                if (b == null || b.el == null || b.el.a == null) continue;
                string metin = b.alt ? AmgMontAltMetin : ksSonAd;
                if (!oynuyor)
                {
                    if (b.el.kare == null) continue;
                    b.el.kare = null;
                    KsYaziTekYerles(b.el, dg, dy, metin);
                    continue;
                }
                var a = b.el.a;
                // u263: baskı kumaşa yapışık: göğsündeki noktayla birlikte kayar VE kumaşla aynı açıyla döner (u256'da yalnız
                // kayıyordu: mont dönerken yazı kumaşın üstünde yerinden oynuyordu)
                var p = m.ag.Bukulmus(a.cx, a.cy, dg, dy, out float donme);
                var u = KeMontAg.Dondur(new Vector2(a.ux * dg, a.uy * dy), donme);
                var v = KeMontAg.Dondur(new Vector2(a.vx * dg, a.vy * dy), donme);
                var q = m.dortgen[i];
                q.cx = p.x / dg; q.cy = p.y / dy;
                q.ux = u.x / dg; q.uy = u.y / dy;
                q.vx = v.x / dg; q.vy = v.y / dy;
                b.el.kare = q;
                KsYaziTekYerles(b.el, dg, dy, metin);
            }
        }
    }
}
