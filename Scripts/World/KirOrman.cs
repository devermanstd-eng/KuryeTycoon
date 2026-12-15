using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace KuryeTycoon
{
    /// <summary>
    /// Şehrin çevresindeki kırı canlandıran bitki örtüsü (organik şehir):
    ///  • Ormanlar: geniş lekeler halinde; tepelerde sık ve çam ağırlıklı, ovada yapraklı koru ve ağaçlıklar.
    ///  • Çalı çitleri: bazı tarlaların kenarları boyunca alçak çalı sırası.
    ///  • Meyve bahçeleri: çiftliklerin ve köylerin yanında sıra sıra küçük yuvarlak ağaçlar.
    /// Binlerce ağaç tek tek nesne olmasın diye ağaçlar alçak poligonlu, kendi üretilen geometri; malzeme başına
    /// tek mesh (statik toplu çizim). Ağaçlar tarla, yol, nehir, köy ve banliyö kuşağına girmez; arazinin yüksekliğine oturur.
    /// Grafik kalitesi düşükse daha seyrek.
    /// </summary>
    public static class KirOrman
    {
        // Dünya: 1 kare = 10 m, −Z yukarı. Kır zemini z = +0,012 − Tepe.
        const float ZeminZ = 0.012f;

        static readonly Color[] YaprakRenk =
        {
            new Color(0.27f, 0.47f, 0.22f),   // yapraklı, koyu
            new Color(0.38f, 0.56f, 0.25f),   // yapraklı, açık
            new Color(0.48f, 0.55f, 0.24f),   // sarımsı yeşil (kavak, söğüt)
            new Color(0.17f, 0.34f, 0.22f),   // çam
            new Color(0.44f, 0.60f, 0.30f),   // meyve ağacı
        };
        static readonly Color GovdeRenk = new Color(0.36f, 0.27f, 0.20f);

        class Parca
        {
            public readonly List<Vector3> v = new List<Vector3>();
            public readonly List<Vector3> n = new List<Vector3>();
            public readonly List<int> t = new List<int>();

            /// <summary>Düz gölgeli üçgen (alçak poligon görünümü); yüz dışarı baksın diye merkezden uzağa çevrilir.</summary>
            public void Ucgen(Vector3 a, Vector3 b, Vector3 c, Vector3 merkez)
            {
                var nr = Vector3.Cross(b - a, c - a);
                if (Vector3.Dot(nr, (a + b + c) / 3f - merkez) < 0f) { var tmp = b; b = c; c = tmp; nr = -nr; }
                nr.Normalize();
                int i = v.Count;
                v.Add(a); v.Add(b); v.Add(c);
                n.Add(nr); n.Add(nr); n.Add(nr);
                t.Add(i); t.Add(i + 1); t.Add(i + 2);
            }
        }

        static readonly Parca[] parcalar = new Parca[6];   // 0–4 yaprak renkleri, 5 gövde
        static System.Random rng;

        // ---------------------------------------------------------------- boyalı taç (u79)
        // Örnek dioramadaki gibi: taçlar alçak poligonlu ikosahedron yerine küme küme küçük yaprak kartları
        // (KuryeTycoon/BoyaliYaprak; kartın biçimi, küresel ışık ve mevsim rengi gölgelendiricide). İki kart grubu: yapraklı
        // (mevsimle sararır; ağaç başına çeşit köşede) ve iğne yapraklı (her mevsim yeşil).
        class Kartlar
        {
            public readonly List<Vector3> v = new List<Vector3>(), n = new List<Vector3>(), merkez = new List<Vector3>();
            public readonly List<Vector4> uv = new List<Vector4>();
            public readonly List<Color32> c = new List<Color32>();
            public readonly List<int> t = new List<int>();
        }
        // kartlar 12 × 12 karelik parçalara bölünür: tek dev mesh her karede (gölgede de) bütünüyle çiziliyordu
        static Dictionary<long, Kartlar> yaprakKart, igneKart;
        const float KartParca = 12f;
        static Kartlar KartAl(Dictionary<long, Kartlar> d, Vector3 p)
        {
            long k = ((long)Mathf.FloorToInt(p.x / KartParca) + 1000) << 20 | (long)(Mathf.FloorToInt(p.y / KartParca) + 1000);
            if (!d.TryGetValue(k, out var kt)) { kt = new Kartlar(); d[k] = kt; }
            return kt;
        }
        static float kartCarpan = 1f;      // kentten uzakta daha az kart (kamera az görür)
        static int agacCesit;              // o an kurulan ağacın sonbahar çeşidi (0–2)
        static readonly Vector3[] TonCarpan =
        {
            new Vector3(0.82f, 0.86f, 0.86f), new Vector3(1f, 1f, 1f), new Vector3(1.12f, 1.0f, 0.92f),
            new Vector3(1f, 1f, 1f), new Vector3(1.08f, 1.06f, 1.0f),
        };

        static float Rs() => (float)rng.NextDouble() * 2f - 1f;
        static Vector3 RastgeleYon()
        {
            Vector3 p;
            do p = new Vector3(Rs(), Rs(), Rs()); while (p.sqrMagnitude > 1f || p.sqrMagnitude < 1e-4f);
            return p;
        }

        /// <summary>Küre biçimli yaprak kümesi (−Z yukarı): kartlar çoğunlukla yüzeye yakın, dışa bakar; alt yüz basık.</summary>
        static void KartKume(Dictionary<long, Kartlar> grup, Vector3 m, float r, int adet, int renk)
        {
            var k = KartAl(grup, m);
            float kartBoyu = r * 0.6f;      // örnekteki dolgunluk daha az kartla (orman binlerce ağaç)
            var tc = TonCarpan[Mathf.Clamp(renk, 0, TonCarpan.Length - 1)];
            float w = 1.5f + agacCesit;
            for (int i = 0; i < adet; i++)
            {
                var d = RastgeleYon();
                if (d.z > 0.4f) d.z *= 0.5f;                                   // alt yüz (+Z aşağı) basık
                float uz = Mathf.Lerp(0.35f, 1f, Mathf.Sqrt((float)rng.NextDouble())) * r;
                var o = m + d.normalized * uz;
                var nr = (d.normalized + RastgeleYon() * 0.6f).normalized;
                var sag = Vector3.Cross(nr, RastgeleYon()).normalized;
                var ust = Vector3.Cross(nr, sag).normalized;
                float s = kartBoyu * (0.7f + (float)rng.NextDouble() * 0.6f) * 0.5f;
                sag *= s; ust *= s;
                float ton = 0.85f + (float)rng.NextDouble() * 0.3f;
                float rr = ton * tc.x, gg = ton * tc.y, bb = ton * tc.z;
                double sans = rng.NextDouble();
                if (renk != 3 && sans < 0.10) { rr *= 0.62f; bb *= 0.55f; }               // dönmemiş (yeşilimsi)
                else if (renk != 3 && sans < 0.18) { rr *= 0.72f; gg *= 0.62f; bb *= 0.6f; } // kurumuş (kahve)
                rr *= 0.85f; gg *= 0.85f; bb *= 0.85f;
                var col = new Color32((byte)Mathf.Clamp(rr * 255f, 0f, 255f), (byte)Mathf.Clamp(gg * 255f, 0f, 255f), (byte)Mathf.Clamp(bb * 255f, 0f, 255f), (byte)rng.Next(256));
                int b0 = k.v.Count;
                k.v.Add(o - sag - ust); k.v.Add(o + sag - ust); k.v.Add(o + sag + ust); k.v.Add(o - sag + ust);
                k.uv.Add(new Vector4(0f, 0f, r, w)); k.uv.Add(new Vector4(1f, 0f, r, w)); k.uv.Add(new Vector4(1f, 1f, r, w)); k.uv.Add(new Vector4(0f, 1f, r, w));
                for (int j = 0; j < 4; j++) { k.n.Add(nr); k.merkez.Add(m); k.c.Add(col); }
                k.t.Add(b0); k.t.Add(b0 + 1); k.t.Add(b0 + 2); k.t.Add(b0); k.t.Add(b0 + 2); k.t.Add(b0 + 3);
            }
        }

        /// <summary>Elipsoid taçı (eski ikosahedronun yeri) birkaç kümeye böler: örnekteki gibi kabarık, öbek öbek.</summary>
        static void BoyaliTac(int renk, Vector3 merkez, Vector3 olcek)
        {
            float r = (olcek.x + olcek.y) * 0.5f;
            int kume = r > 0.2f ? 5 : r > 0.1f ? 3 : 1;
            var hedef = renk == 3 ? igneKart : yaprakKart;
            for (int i = 0; i < kume; i++)
            {
                var m = kume == 1 ? merkez : merkez + Vector3.Scale(RastgeleYon(), olcek) * 0.5f;
                float kr = r * (kume == 1 ? 1f : 0.62f) * (0.85f + (float)rng.NextDouble() * 0.3f);
                int adet = Mathf.Max(12, Mathf.RoundToInt((kume == 1 ? 40 : 55) * kartCarpan));
                KartKume(hedef, m, kr, adet, renk);
            }
        }

        // İkosahedron (yuvarlak taç): 12 köşe, 20 yüz
        static readonly Vector3[] ikoV;
        static readonly int[] ikoT =
        {
            0, 11, 5, 0, 5, 1, 0, 1, 7, 0, 7, 10, 0, 10, 11, 1, 5, 9, 5, 11, 4, 11, 10, 2, 10, 7, 6, 7, 1, 8,
            3, 9, 4, 3, 4, 2, 3, 2, 6, 3, 6, 8, 3, 8, 9, 4, 9, 5, 2, 4, 11, 6, 2, 10, 8, 6, 7, 9, 8, 1
        };

        static KirOrman()
        {
            float f = (1f + Mathf.Sqrt(5f)) / 2f;
            ikoV = new[]
            {
                new Vector3(-1, f, 0), new Vector3(1, f, 0), new Vector3(-1, -f, 0), new Vector3(1, -f, 0),
                new Vector3(0, -1, f), new Vector3(0, 1, f), new Vector3(0, -1, -f), new Vector3(0, 1, -f),
                new Vector3(f, 0, -1), new Vector3(f, 0, 1), new Vector3(-f, 0, -1), new Vector3(-f, 0, 1)
            };
            for (int i = 0; i < ikoV.Length; i++) ikoV[i] = ikoV[i].normalized;
        }

        // ---------------------------------------------------------------- uzak görünüm (u136)
        // Kır ormanı 577 parça, ~6,6 milyon üçgen: ekran kartının ~5 ms'si (Performans Ölçümü 06.12; şehre genel bakışta orman hep
        // uzakta). Her kart parçasına bir uzak görünüm: kartların üçte biri, boşluk kalmasın diye 1,7 kat büyük. Parça ekranın
        // UzakEsik'inden büyük görününce (yakınlaşınca) tam kartlar çizilir.
        const int UzakAdim = 3;
        const float UzakBuyut = 1.7f, UzakEsik = 0.22f;

        static void UzakGorunumEkle(GameObject go, MeshRenderer yakin, Kartlar k, string ad)
        {
            int kart = k.v.Count / 4;
            if (kart < UzakAdim * 2) return;
            // u149: listeler baştan doğru boyda (büyürken kopyalanmasın: 577 parça, ~4 milyon köşe)
            int kk = (kart + UzakAdim - 1) / UzakAdim * 4;
            var v = new List<Vector3>(kk); var n = new List<Vector3>(kk); var uv = new List<Vector4>(kk); var mk = new List<Vector3>(kk);
            var c = new List<Color32>(kk); var t = new List<int>(kk / 4 * 6);
            for (int i = 0; i < kart; i += UzakAdim)
            {
                int a = i * 4;
                var o = (k.v[a] + k.v[a + 1] + k.v[a + 2] + k.v[a + 3]) * 0.25f;
                int b0 = v.Count;
                for (int j = 0; j < 4; j++)
                {
                    v.Add(o + (k.v[a + j] - o) * UzakBuyut);
                    n.Add(k.n[a + j]); uv.Add(k.uv[a + j]); mk.Add(k.merkez[a + j]); c.Add(k.c[a + j]);
                }
                t.Add(b0); t.Add(b0 + 1); t.Add(b0 + 2); t.Add(b0); t.Add(b0 + 2); t.Add(b0 + 3);
            }
            var mesh = new Mesh { name = ad + "_Uzak", indexFormat = IndexFormat.UInt32 };
            mesh.SetVertices(v); mesh.SetNormals(n); mesh.SetUVs(0, uv); mesh.SetUVs(1, mk); mesh.SetColors(c);
            mesh.SetTriangles(t, 0);
            mesh.RecalculateBounds();
            var uzak = new GameObject("Uzak");
            uzak.transform.SetParent(go.transform, false);
            uzak.AddComponent<MeshFilter>().sharedMesh = mesh;
            var mr = uzak.AddComponent<MeshRenderer>();
            mr.sharedMaterial = yakin.sharedMaterial;
            mr.shadowCastingMode = yakin.shadowCastingMode;
            mr.receiveShadows = true;
            var grup = go.AddComponent<LODGroup>();
            grup.SetLODs(new[] { new LOD(UzakEsik, new Renderer[] { yakin }), new LOD(0.0005f, new Renderer[] { mr }) });
            grup.RecalculateBounds();
        }

        /// <summary>Kır bitki örtüsünü kurar. ornek: şehrin bir malzemesi (aynı gölgelendirici); dolu: köy/çiftlik noktaları.</summary>
        static bool[,] acikIzgara;
        static int acikW, acikH;

        /// <summary>Kırda bu nokta tarla, yol, çiftlik ya da köy dışında mı (çayır çimi için). Kurulmadıysa false.</summary>
        public static bool AcikAlan(Vector2 p)
        {
            if (acikIzgara == null) return false;
            int i = Mathf.RoundToInt((p.x + 43f) / 0.5f), j = Mathf.RoundToInt((p.y + 43f) / 0.5f);
            if (i < 0 || j < 0 || i >= acikW || j >= acikH) return false;
            return !acikIzgara[i, j];
        }

        public static void Kur(Transform parent, CityMap map, Material ornek, IList<Vector2> dolu, int tohum)
        {
            if (!CityMap.Organik || map == null) return;
            OncekiniBitir();   // u139
            var olc = System.Diagnostics.Stopwatch.StartNew();   // u139: bölüm süreleri (Console)
            var olcYazi = new System.Text.StringBuilder();
            void Olc(string ad) { olcYazi.Append(ad).Append(' ').Append(olc.Elapsed.TotalMilliseconds.ToString("0")).Append(", "); olc.Restart(); }
            rng = new System.Random(tohum);
            for (int i = 0; i < parcalar.Length; i++) parcalar[i] = new Parca();
            yaprakKart = new Dictionary<long, Kartlar>(); igneKart = new Dictionary<long, Kartlar>();

            int seviye = GrafikKalitesi.Seviye;
            float yogunluk = GrafikKalitesi.UstKalite ? 1.3f : seviye == GrafikKalitesi.Yuksek ? 1f : seviye == GrafikKalitesi.Orta ? 0.75f : 0.5f;
            int W = CityMap.Width, H = CityMap.Height;
            const float Pay = 43f;                          // kır zemini KirPay (44) içinde kal
            float B = CityMap.Banliyo + 1.5f;

            // Hızlı doluluk ızgarası (yarım kare): tarlalar, yollar, nehir, köy ve çiftlikler
            const float A = 0.5f;
            int gw = Mathf.CeilToInt((W + 2 * Pay) / A) + 1, gh = Mathf.CeilToInt((H + 2 * Pay) / A) + 1;
            var izgara = new bool[gw, gh];
            acikIzgara = izgara; acikW = gw; acikH = gh;
            void Isaretle(Rect r)
            {
                int i0 = Mathf.Max(0, Mathf.FloorToInt((r.xMin + Pay) / A)), i1 = Mathf.Min(gw - 1, Mathf.CeilToInt((r.xMax + Pay) / A));
                int j0 = Mathf.Max(0, Mathf.FloorToInt((r.yMin + Pay) / A)), j1 = Mathf.Min(gh - 1, Mathf.CeilToInt((r.yMax + Pay) / A));
                for (int i = i0; i <= i1; i++) for (int j = j0; j <= j1; j++) izgara[i, j] = true;
            }
            bool plan = CityMap.KirPlanli;
            foreach (var f in map.Fields)
            {
                if (!f.Cokgen) { Isaretle(new Rect(f.r.xMin - 0.15f, f.r.yMin - 0.15f, f.r.width + 0.3f, f.r.height + 0.3f)); continue; }
                // Çokgen tarla: saran dikdörtgenin içinde, çokgene 0,15 kareden yakın hücreler
                int i0 = Mathf.Max(0, Mathf.FloorToInt((f.r.xMin - 0.15f + Pay) / A)), i1 = Mathf.Min(gw - 1, Mathf.CeilToInt((f.r.xMax + 0.15f + Pay) / A));
                int j0 = Mathf.Max(0, Mathf.FloorToInt((f.r.yMin - 0.15f + Pay) / A)), j1 = Mathf.Min(gh - 1, Mathf.CeilToInt((f.r.yMax + 0.15f + Pay) / A));
                for (int i = i0; i <= i1; i++)
                    for (int j = j0; j <= j1; j++)
                        if (CityMap.TarlaIci(f, new Vector2(i * A - Pay, j * A - Pay)) > -0.3f) izgara[i, j] = true;
            }
            if (plan)
            {
                // Plan kırsalı veriyorsa: eğri yolların çevresi (uzaklık ızgarasından) ve şehir zemininin örttüğü kareler dolu
                for (int i = 0; i < gw; i++)
                    for (int j = 0; j < gh; j++)
                    {
                        var q = new Vector2(i * A - Pay, j * A - Pay);
                        if (CityMap.KirYoluYakin(q, 0.4f)) { izgara[i, j] = true; continue; }
                        int tx = Mathf.RoundToInt(q.x), ty = Mathf.RoundToInt(q.y);
                        if (tx >= 0 && ty >= 0 && tx < W && ty < H && !SehirPlani.SafKir(tx, ty)) izgara[i, j] = true;
                    }
            }
            else
            foreach (var r in CityMap.CountryRoads)
            {
                var mn = Vector2.Min(r.a, r.b); var mx = Vector2.Max(r.a, r.b);
                Isaretle(Rect.MinMaxRect(mn.x - 0.75f, mn.y - 0.75f, mx.x + 0.75f, mx.y + 0.75f));
            }
            foreach (var p in map.Farms) Isaretle(new Rect(p.x - 1.2f, p.y - 1.0f, 3.0f, 2.2f));
            if (dolu != null) foreach (var p in dolu) Isaretle(new Rect(p.x - 0.7f, p.y - 0.7f, 1.4f, 1.4f));
            bool Bos(Vector2 p)
            {
                int i = Mathf.RoundToInt((p.x + Pay) / A), j = Mathf.RoundToInt((p.y + Pay) / A);
                if (i < 0 || j < 0 || i >= gw || j >= gh) return false;
                return !izgara[i, j];
            }
            Olc("ızgara");
            // u139: ağaçların geometrisi arka plan iş parçacığında hesaplanır (açılışta ~6 sn sürüyordu); mesh'ler sonra, karede
            // birkaç ms (Adim, City3D.LateUpdate). Ortak önbellekler (nehir, kır yolu, kent uzaklığı) önce burada ısınır.
            CityMap.KenteUzaklik(Vector2.zero); CityMap.KirNehirYakin(Vector2.zero, 0.5f); CityMap.KirYoluYakin(Vector2.zero, 0.5f);
            Arazi.Tepe(0f, 0f);
            float Uzak(Vector2 p) => Mathf.Max(Mathf.Max(-p.x, p.x - (W - 1)), Mathf.Max(-p.y, p.y - (H - 1)));
            float Z(Vector2 p) => ZeminZ - Arazi.Tepe(p.x, p.y);

            int ormanAgac = 0, cali = 0, meyve = 0;
            var kokParent = parent;
            hesap = System.Threading.Tasks.Task.Run(() =>
            {
            // 1) Ormanlar: büyük ölçekli gürültü lekesi; tepelere çıktıkça orman artar ve çam ağırlıklı olur
            float adim = seviye == GrafikKalitesi.Dusuk ? 0.75f : 0.6f;
            for (float x = -Pay; x < W - 1 + Pay; x += adim)
                for (float y = -Pay; y < H - 1 + Pay; y += adim)
                {
                    var p = new Vector2(x + ((float)rng.NextDouble() - 0.5f) * adim * 0.9f, y + ((float)rng.NextDouble() - 0.5f) * adim * 0.9f);
                    // Şehre uzaklık: plan kırsalı veriyorsa şehir lekesine (ağaçlar lekenin hemen dışında başlar), yoksa dikdörtgene
                    float u = plan ? CityMap.KenteUzaklik(p) : Uzak(p);
                    if (u < (plan ? 1.6f : B)) continue;
                    float tepe = Arazi.Tepe(p.x, p.y);
                    float leke = Mathf.PerlinNoise(p.x * 0.055f + 71.3f, p.y * 0.055f + 19.7f) * 0.75f
                               + Mathf.PerlinNoise(p.x * 0.16f + 5.1f, p.y * 0.16f + 88.2f) * 0.25f;
                    // Kameranın gördüğü kuşakta (şehre 30 kareye kadar) tarlaların arasında korular; uzak tepelerde geniş ormanlar
                    float esik = 0.47f - Mathf.Clamp01(tepe / 1.6f) * 0.2f;
                    if (u > 30f && rng.NextDouble() < 0.45) continue;        // uzak: kamera az görür, performans
                    if (!Bos(p) || CityMap.KirNehirYakin(p, 0.5f)) continue;
                    if (leke < esik)
                    {
                        // Lekenin dışı: çayıra serpili tek ağaç (kır boş görünmesin)
                        if (rng.NextDouble() > 0.03 * yogunluk) continue;
                    }
                    else
                    {
                        float kenar = Mathf.Clamp01((leke - esik) / 0.05f);     // lekenin kenarında seyrek
                        if (rng.NextDouble() > kenar * 0.9f * yogunluk + 0.03f) continue;
                    }
                    kartCarpan = u > 20f ? 0.35f : u > 10f ? 0.6f : 1f;
                    agacCesit = rng.Next(3);
                    bool cam = tepe > 0.9f ? rng.NextDouble() < 0.8 : tepe > 0.35f ? rng.NextDouble() < 0.45 : rng.NextDouble() < 0.12;
                    float boy = 0.85f + (float)rng.NextDouble() * 0.5f;
                    if (cam) Cam(new Vector3(p.x, p.y, Z(p)), boy);
                    else Yaprakli(new Vector3(p.x, p.y, Z(p)), boy, rng.NextDouble() < 0.5 ? 0 : 1);
                    ormanAgac++;
                }

            Olc("orman");
            // 2) Çalı çitleri: tarla kenarlarında alçak çalı sıraları (tarlaları birbirinden ayırır)
            float citOlasilik = 0.32f * yogunluk;
            foreach (var f in map.Fields)
            {
                if (!f.Cokgen) continue;
                // Çokgen tarla: kenarların bir kısmında (dışında, 0,1 kare) çalı sırası
                int n = f.kose.Length;
                for (int kenar = 0; kenar < n; kenar++)
                {
                    // çokgenin kenarı dikdörtgeninkinden çok (5–8): çalı sayısı eskisine yakın kalsın diye olasılık yarım
                    if (rng.NextDouble() > citOlasilik * 0.5f) continue;
                    Vector2 a = f.kose[kenar], b = f.kose[(kenar + 1) % n];
                    var e = b - a;
                    float boy = e.magnitude;
                    if (boy < 0.8f) continue;
                    var yon = e / boy;
                    var dis = new Vector2(yon.y, -yon.x);
                    for (float d = 0.1f; d < boy; d += 0.32f + (float)rng.NextDouble() * 0.14f)
                    {
                        var p = a + yon * d + dis * 0.1f;
                        if (CityMap.KirYoluYakin(p, 0.3f) || CityMap.KirNehirYakin(p, 0.3f) || CityMap.KenteUzaklik(p) < 1.2f) continue;
                        agacCesit = rng.Next(3); kartCarpan = 0.8f;
                        Cali(new Vector3(p.x, p.y, Z(p)), 0.8f + (float)rng.NextDouble() * 0.5f);
                        cali++;
                    }
                }
            }
            foreach (var f in map.Fields)
            {
                if (f.Cokgen) continue;
                if (Uzak(f.r.center) < B) continue;
                for (int kenar = 0; kenar < 4; kenar++)
                {
                    if (rng.NextDouble() > citOlasilik) continue;
                    var r = f.r;
                    Vector2 a = kenar == 0 ? new Vector2(r.xMin, r.yMin - 0.1f) : kenar == 1 ? new Vector2(r.xMin, r.yMax + 0.1f)
                              : kenar == 2 ? new Vector2(r.xMin - 0.1f, r.yMin) : new Vector2(r.xMax + 0.1f, r.yMin);
                    Vector2 yon = kenar < 2 ? Vector2.right : Vector2.up;
                    float boy = kenar < 2 ? r.width : r.height;
                    for (float d = 0.1f; d < boy; d += 0.32f + (float)rng.NextDouble() * 0.14f)
                    {
                        var p = a + yon * d;
                        if (CityMap.KirYoluYakin(p, 0.35f) || CityMap.KirNehirYakin(p, 0.3f)) continue;
                        Cali(new Vector3(p.x, p.y, Z(p)), 0.8f + (float)rng.NextDouble() * 0.5f);
                        cali++;
                    }
                }
            }

            Olc("çitler");
            // 3) Meyve bahçeleri: çiftliklerin arkasında sıra sıra küçük ağaçlar
            foreach (var c in map.Farms)
            {
                var bas = c + new Vector2(-1.4f, 1.3f);
                for (int i = 0; i < 6; i++)
                    for (int j = 0; j < 4; j++)
                    {
                        var p = bas + new Vector2(i * 0.5f, j * 0.5f);
                        if (CityMap.KirYoluYakin(p, 0.4f) || CityMap.KirNehirYakin(p, 0.4f)) continue;
                        if (!Bos(p)) continue;   // u106: çiftlik avlusunun yapıları ve köy evleri
                        if (rng.NextDouble() < 0.1) continue;
                        agacCesit = rng.Next(3); kartCarpan = 0.8f;
                        Meyve(new Vector3(p.x, p.y, Z(p)), 0.85f + (float)rng.NextDouble() * 0.3f);
                        meyve++;
                    }
            }

            Olc("bahçeler");
            });
            kurulum = MeshleriKur(kokParent, ornek, seviye, () => (ormanAgac, cali, meyve), olc, olcYazi);
        }

        // u139: arka plan hesabı ve sonra karede birkaç ms kurulan mesh'ler
        static System.Threading.Tasks.Task hesap;
        static IEnumerator<bool> kurulum;
        const double AdimButceMs = 4.0;

        /// <summary>Hesap bittiyse ağaç mesh'lerini kurar, karede en çok ~AdimButceMs (City3D.LateUpdate her karede çağırır).</summary>
        public static void Adim()
        {
            if (kurulum == null || hesap == null || !hesap.IsCompleted) return;
            if (hesap.IsFaulted)
            {
                Debug.LogError("Kurye Tycoon · kır ormanı arka planda kurulamadı: " + hesap.Exception?.GetBaseException());
                kurulum = null; hesap = null; yaprakKart = null; igneKart = null;
                return;
            }
            var sw = System.Diagnostics.Stopwatch.StartNew();
            while (kurulum != null && sw.Elapsed.TotalMilliseconds < AdimButceMs)
                if (!kurulum.MoveNext()) { kurulum = null; hesap = null; }
        }

        /// <summary>Şehir yeniden kurulurken: süren hesabı bekler, yarım kalmış mesh kurulumunu bırakır.</summary>
        static void OncekiniBitir()
        {
            if (hesap != null) { try { hesap.Wait(); } catch { } }
            hesap = null; kurulum = null;
        }

        static IEnumerator<bool> MeshleriKur(Transform parent, Material ornek, int seviye, System.Func<(int, int, int)> sayilar,
                                             System.Diagnostics.Stopwatch olc, System.Text.StringBuilder olcYazi)
        {
            if (parent == null) yield break;
            var (ormanAgac, cali, meyve) = sayilar();
            olcYazi.Append(Dil.L("arka plan ")).Append(olc.Elapsed.TotalMilliseconds.ToString("0")).Append(", ");
            olc.Restart();
            Material Mat(string ad, Color c)
            {
                var sh = ornek != null ? ornek.shader : Shader.Find("Universal Render Pipeline/Lit");
                if (sh == null) sh = Shader.Find("Standard");
                var m = new Material(sh) { name = ad };
                if (m.HasProperty("_BaseColor")) m.SetColor("_BaseColor", c);
                m.color = c;
                if (m.HasProperty("_Smoothness")) m.SetFloat("_Smoothness", 0.08f);
                return m;
            }
            var kok = new GameObject("Kır bitki örtüsü (orman, çit, bahçe)").transform;
            kok.SetParent(parent, false);
            for (int i = 0; i < parcalar.Length; i++)
            {
                if (kok == null) yield break;   // şehir yeniden kuruldu
                var pr = parcalar[i];
                if (pr.v.Count == 0) continue;
                var mesh = new Mesh { name = "KirOrman_" + i, indexFormat = IndexFormat.UInt32 };
                mesh.SetVertices(pr.v);
                mesh.SetNormals(pr.n);
                mesh.SetTriangles(pr.t, 0);
                mesh.RecalculateBounds();
                var go = new GameObject(i < 5 ? "Ağaçlar · " + i : "Ağaç gövdeleri");
                go.transform.SetParent(kok, false);
                go.AddComponent<MeshFilter>().sharedMesh = mesh;
                var mr = go.AddComponent<MeshRenderer>();
                mr.sharedMaterial = Mat(i < 5 ? "KirYaprak" + i : "KirGovde", i < 5 ? YaprakRenk[i] : GovdeRenk);
                mr.shadowCastingMode = seviye == GrafikKalitesi.Dusuk ? ShadowCastingMode.Off : ShadowCastingMode.On;
                mr.receiveShadows = true;
                parcalar[i] = null;
                yield return true;
            }
            // u79: boyalı taçlar (yapraklı ve iğne yapraklı) iki mesh
            var ysh = Shader.Find("KuryeTycoon/BoyaliYaprak");
            int kartSay = 0;
            Material[] kartMat = new Material[2];
            for (int g = 0; g < 2 && ysh != null; g++)
            {
                var m = new Material(ysh) { name = g == 0 ? "KirYaprakKart" : "KirIgneKart" };
                var taban = g == 0 ? YaprakRenk[1] : new Color(0.20f, 0.38f, 0.24f);
                m.SetColor("_BaseColor", taban);
                m.SetFloat("_SabitRenk", g == 0 ? 0f : 1f);
                m.SetFloat("_Dokum", g == 0 ? 1f : 0f);
                m.SetFloat("_Ruzgar", 0f);             // dünya −Z yukarı: gölgelendiricinin rüzgârı Y yukarı bekler
                m.SetFloat("_FircaOlcek", 30f);        // dünya birimi 10 m
                m.renderQueue = 2550;                  // SSAO'dan sonra (taç içi griye boyanmasın)
                kartMat[g] = m;
            }
            for (int g = 0; g < 2 && ysh != null; g++)
            foreach (var kv in g == 0 ? yaprakKart : igneKart)
            {
                var k = kv.Value;
                if (k.v.Count == 0) continue;
                if (kok == null) yield break;
                kartSay += k.v.Count / 4;
                var mesh = new Mesh { name = g == 0 ? "KirOrman_BoyaliYaprak" : "KirOrman_BoyaliIgne", indexFormat = IndexFormat.UInt32 };
                mesh.SetVertices(k.v); mesh.SetNormals(k.n); mesh.SetUVs(0, k.uv); mesh.SetUVs(1, k.merkez); mesh.SetColors(k.c);
                mesh.SetTriangles(k.t, 0);
                mesh.RecalculateBounds();
                var go = new GameObject(g == 0 ? "Ağaç taçları (boyalı)" : "Çam taçları (boyalı)");
                go.transform.SetParent(kok, false);
                go.AddComponent<MeshFilter>().sharedMesh = mesh;
                var mr = go.AddComponent<MeshRenderer>();
                mr.sharedMaterial = kartMat[g];
                mr.shadowCastingMode = seviye == GrafikKalitesi.Dusuk ? ShadowCastingMode.Off : ShadowCastingMode.On;
                mr.receiveShadows = true;
                UzakGorunumEkle(go, mr, k, mesh.name);   // u136
                yield return true;
            }
            yaprakKart = null; igneKart = null;
            olcYazi.Append("mesh ").Append(olc.Elapsed.TotalMilliseconds.ToString("0")).Append(Dil.L(" (kare kare), "));
            Debug.Log($"Kurye Tycoon: kır bitki örtüsü: {ormanAgac} orman ağacı, {cali} çalı, {meyve} meyve ağacı, {kartSay} boyalı yaprak kartı ({olcYazi}ms).");
        }

        // ---------------------------------------------------------------- ağaç geometrileri (−Z yukarı)

        static void Govde(Vector3 taban, float r, float boy)
        {
            var pr = parcalar[5];
            var merkez = taban + new Vector3(0f, 0f, -boy * 0.5f);
            for (int k = 0; k < 4; k++)
            {
                float a0 = k * Mathf.PI * 0.5f + 0.4f, a1 = a0 + Mathf.PI * 0.5f;
                var d0 = new Vector3(Mathf.Cos(a0) * r, Mathf.Sin(a0) * r, 0f);
                var d1 = new Vector3(Mathf.Cos(a1) * r, Mathf.Sin(a1) * r, 0f);
                var ust = new Vector3(0f, 0f, -boy);
                pr.Ucgen(taban + d0, taban + d1, taban + d1 * 0.7f + ust, merkez);
                pr.Ucgen(taban + d0, taban + d1 * 0.7f + ust, taban + d0 * 0.7f + ust, merkez);
            }
        }

        /// <summary>Yuvarlak taç: rastgele bozulmuş ikosahedron (her ağaç biraz farklı).</summary>
        static void Tac(int renk, Vector3 merkez, Vector3 olcek)
        {
            if (yaprakKart != null) { BoyaliTac(renk, merkez, olcek); return; }   // u79
            var pr = parcalar[renk];
            var k = new Vector3[12];
            for (int i = 0; i < 12; i++)
            {
                float boz = 0.85f + (float)rng.NextDouble() * 0.3f;
                k[i] = merkez + Vector3.Scale(ikoV[i] * boz, olcek);
            }
            for (int i = 0; i < ikoT.Length; i += 3) pr.Ucgen(k[ikoT[i]], k[ikoT[i + 1]], k[ikoT[i + 2]], merkez);
        }

        static void Yaprakli(Vector3 taban, float boy, int renk)
        {
            float h = 0.95f * boy;                 // ≈ 8–12 m
            Govde(taban, 0.04f, h * 0.45f);
            float r = 0.3f * boy;
            Tac(renk, taban + new Vector3(0f, 0f, -h * 0.62f), new Vector3(r, r, r * 0.9f));
            if (rng.NextDouble() < 0.45)
            {
                float a = (float)rng.NextDouble() * Mathf.PI * 2f;
                Tac(renk, taban + new Vector3(Mathf.Cos(a) * r * 0.55f, Mathf.Sin(a) * r * 0.55f, -h * 0.5f), new Vector3(r * 0.7f, r * 0.7f, r * 0.62f));
            }
        }

        static void Cam(Vector3 taban, float boy)
        {
            var pr = parcalar[3];
            float h = 1.25f * boy;                 // ≈ 11–17 m
            Govde(taban, 0.035f, h * 0.2f);
            if (igneKart != null)
            {
                // u79: koni yerine üst üste daralan kart kümeleri (örnekteki fırça darbeli taç)
                for (int kat = 0; kat < 4; kat++)
                {
                    float y = h * (0.28f + kat * 0.19f);
                    float r = 0.24f * boy * (1f - kat * 0.2f);
                    KartKume(igneKart, taban + new Vector3(0f, 0f, -y), r, Mathf.Max(10, Mathf.RoundToInt(45 * kartCarpan * (1f - kat * 0.15f))), 3);
                }
                return;
            }
            // Üst üste iki koni (8 kenar)
            for (int kat = 0; kat < 2; kat++)
            {
                float alt = h * (0.14f + kat * 0.34f), ust = h * (kat == 0 ? 0.72f : 1f);
                float r = 0.27f * boy * (kat == 0 ? 1f : 0.72f);
                var tepe = taban + new Vector3(0f, 0f, -ust);
                var merkez = taban + new Vector3(0f, 0f, -(alt + ust) * 0.5f);
                for (int k = 0; k < 8; k++)
                {
                    float a0 = k * Mathf.PI / 4f, a1 = a0 + Mathf.PI / 4f;
                    var p0 = taban + new Vector3(Mathf.Cos(a0) * r, Mathf.Sin(a0) * r, -alt);
                    var p1 = taban + new Vector3(Mathf.Cos(a1) * r, Mathf.Sin(a1) * r, -alt);
                    pr.Ucgen(p0, p1, tepe, merkez);
                    pr.Ucgen(p0, p1, taban + new Vector3(0f, 0f, -alt), merkez);   // alt kapak
                }
            }
        }

        static void Cali(Vector3 taban, float boy)
        {
            float r = 0.13f * boy;
            Tac(rng.NextDouble() < 0.6 ? 0 : 2, taban + new Vector3(0f, 0f, -r * 0.7f), new Vector3(r * 1.2f, r * 1.2f, r * 0.85f));
        }

        static void Meyve(Vector3 taban, float boy)
        {
            float h = 0.45f * boy;                 // ≈ 4–5 m
            Govde(taban, 0.025f, h * 0.5f);
            float r = 0.16f * boy;
            Tac(4, taban + new Vector3(0f, 0f, -h * 0.75f), new Vector3(r, r, r * 0.85f));
        }
    }
}
