using System.Collections.Generic;
using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>
    /// Kır eteği (u117): dokulu kır zemininin (City3D.KirZeminiKur, şehrin 44 kare ötesine kadar) dışında, kameranın
    /// geniş ekranda (21:9'a kadar) ve en uzakta bile göreceği her yeri örten ikinci, kaba zemin. HUD v2'de sol çubuk ve
    /// üst çubuk kalkınca harita bütün ekranı kapladı; geniş ekranda kenarlarda boş (lacivert) şeritler görünüyordu.
    ///  • Doku: kır çimeniyle aynı tonlar, üstünde rastgele tarla yamaları (Voronoi; ekin sıraları, kenarda çit izi);
    ///    renkler şehrin kendi tarlalarından, mevsime göre aynı karışımla. Mevsim değişince doku yeniden üretilir.
    ///  • Yükseklik: kır zemininin kenarında onunla tam aynı (Arazi.Tepe), dışarıda yavaşça aynı gürültüyle tepelere geçer;
    ///    nehrin uzantısı boyunca vadi (su düz akar). Kır zemininin altında kalan iç kısım aşağı itilir (üstünden taşmaz).
    ///  • Nehir: kollar kır zemininin kenarında bitmez, eteğin sonuna kadar düz devam eder (NehirUzantilari,
    ///    OrganikSehir3D.KirNehirKur bunları da çizer).
    /// Gölge düşürmez, yalnız alır. Kamera arka plan rengi de koyu çimene çekilir (en uç durumda bile şerit lacivert olmasın).
    /// </summary>
    public static class KirEtek
    {
        /// <summary>Etek, kır zemininin dış kenarından bu kadar kare dışarı uzanır.</summary>
        public const float Pay = 220f;
        const float Adim = 2f;           // mesh ızgarası (kare); kır zemininin 1 karelik ızgarasıyla hizalı
        const float HucreBoy = 9f;       // tarla yamalarının ortalama boyu (kare)
        const float TepeBoy = 2.6f;      // Arazi ile aynı

        static readonly Texture2D[] dokular = new Texture2D[5];
        static Material malzeme;
        static float ex0, ey0, ew, eh;

        static float Karma(int x, int y, int s)
        {
            unchecked
            {
                uint h = (uint)(x * 374761393 + y * 668265263 + s * 982451653);
                h = (h ^ (h >> 13)) * 1274126177u;
                h ^= h >> 16;
                return (h & 0xFFFFFF) / 16777216f;
            }
        }

        /// <summary>Nehir kollarının şehir dışına çıkan uçlarından eteğin sonuna kadar düz uzantılar (a, b, genişlik).</summary>
        public static List<(Vector2 a, Vector2 b, float g)> NehirUzantilari()
        {
            var l = new List<(Vector2, Vector2, float)>();
            if (!CityMap.Organik) return l;
            var kollar = CityMap.KirNehir;
            if (kollar == null) return l;
            int W = CityMap.Width, H = CityMap.Height;
            bool Disarida(Vector2 p) => p.x < -0.5f || p.y < -0.5f || p.x > W - 0.5f || p.y > H - 0.5f;
            foreach (var kol in kollar)
            {
                int n = kol.P.Count;
                if (n < 2) continue;
                // Şehirden uzak olan uç (kolun dışarıdaki ucu) dışarı uzatılır
                for (int u = 0; u < 2; u++)
                {
                    int i = u == 0 ? n - 1 : 0, j = u == 0 ? n - 2 : 1;
                    var p = kol.P[i];
                    if (!Disarida(p)) continue;
                    var d = (p - kol.P[j]).normalized;
                    if (d.sqrMagnitude < 0.5f) continue;
                    l.Add((p, p + d * (Pay + 120f), kol.G[i]));
                }
            }
            return l;
        }

        static float SegUzak(Vector2 p, Vector2 a, Vector2 b)
        {
            var ab = b - a;
            float t = Mathf.Clamp01(Vector2.Dot(p - a, ab) / Mathf.Max(1e-5f, ab.sqrMagnitude));
            return Vector2.Distance(p, a + ab * t);
        }

        /// <summary>Kır zemininin (x0, y0, w, h) çevresine eteği kurar. parent: City3D kökü.</summary>
        public static GameObject Kur(Transform parent, CityMap map, float x0, float y0, float w, float h, int durum)
        {
            ex0 = x0 - Pay; ey0 = y0 - Pay; ew = w + 2f * Pay; eh = h + 2f * Pay;
            if (dokular[durum] == null) dokular[durum] = Doku(map, durum);
            if (malzeme == null)
            {
                var sh = Shader.Find("Universal Render Pipeline/Lit");
                if (sh == null) sh = Shader.Find("Standard");
                if (sh == null) return null;
                malzeme = new Material(sh) { name = "KirEtek" };
                if (malzeme.HasProperty("_BaseColor")) malzeme.SetColor("_BaseColor", Color.white);
                if (malzeme.HasProperty("_Smoothness")) malzeme.SetFloat("_Smoothness", 0.03f);
                if (malzeme.HasProperty("_Metallic")) malzeme.SetFloat("_Metallic", 0f);
                if (malzeme.HasProperty("_Cull")) malzeme.SetFloat("_Cull", 0f);
            }
            DokuAta(dokular[durum]);

            bool organik = CityMap.Organik;
            var uzanti = NehirUzantilari();
            int nx = Mathf.RoundToInt(ew / Adim), ny = Mathf.CeilToInt(eh / Adim);
            var v = new Vector3[(nx + 1) * (ny + 1)];
            var uv = new Vector2[v.Length];
            var kenarTepe = new Dictionary<long, float>();
            float KenarTepe(float x, float y)
            {
                long k = ((long)Mathf.RoundToInt(x * 2f) << 32) ^ (uint)Mathf.RoundToInt(y * 2f);
                if (!kenarTepe.TryGetValue(k, out float t)) { t = Arazi.Tepe(x, y); kenarTepe[k] = t; }
                return t;
            }
            for (int j = 0; j <= ny; j++)
                for (int i = 0; i <= nx; i++)
                {
                    float x = ex0 + i * Adim, y = Mathf.Min(ey0 + eh, ey0 + j * Adim);
                    float z = 0f;
                    // Kır zemininin içinde (kenardan uzaklık di > 0) ya da dışında (do > 0)
                    float dx = Mathf.Max(x0 - x, x - (x0 + w)), dy = Mathf.Max(y0 - y, y - (y0 + h));
                    float disari = Mathf.Max(dx, dy);
                    if (disari < -0.01f)
                    {
                        // Kır zemininin altında: aşağı it (kenara yakın az, içeride çok)
                        z = -disari < 2.5f ? 0.15f : 3f;
                        if (organik && -disari < 2.5f) z -= KenarTepe(x, y);
                    }
                    else if (organik)
                    {
                        var p = new Vector2(x, y);
                        float cx = Mathf.Clamp(x, x0, x0 + w), cy = Mathf.Clamp(y, y0, y0 + h);
                        float kenar = KenarTepe(cx, cy);
                        float nse = Mathf.PerlinNoise(x * 0.045f + 13.1f, y * 0.045f + 7.7f) * 0.7f + Mathf.PerlinNoise(x * 0.11f + 3.3f, y * 0.11f + 41.9f) * 0.3f;
                        float serbest = TepeBoy * (0.35f + 0.65f * nse);
                        float vadi = 1f;
                        foreach (var (a, b, g) in uzanti)
                            vadi = Mathf.Min(vadi, Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(1.5f + g * 0.5f, 10f, SegUzak(p, a, b))));
                        float tepe = Mathf.Lerp(kenar, serbest * vadi, Mathf.SmoothStep(0f, 1f, disari / 10f));
                        z = -tepe;
                    }
                    int q = j * (nx + 1) + i;
                    v[q] = new Vector3(x, y, z);
                    uv[q] = new Vector2((x - ex0) / ew, (y - ey0) / eh);
                }
            var tr = new int[nx * ny * 6];
            int kk = 0;
            for (int j = 0; j < ny; j++)
                for (int i = 0; i < nx; i++)
                {
                    int a = j * (nx + 1) + i, b = a + 1, c = a + nx + 1, d = c + 1;
                    tr[kk++] = a; tr[kk++] = c; tr[kk++] = b;
                    tr[kk++] = b; tr[kk++] = c; tr[kk++] = d;
                }
            var m = new Mesh { name = "KirEtek", indexFormat = UnityEngine.Rendering.IndexFormat.UInt32 };
            m.vertices = v;
            m.uv = uv;
            m.triangles = tr;
            m.RecalculateNormals();
            var nr = m.normals;
            if (nr.Length > 0 && nr[0].z > 0f)
            {
                for (int q = 0; q < tr.Length; q += 3) { int tmp = tr[q + 1]; tr[q + 1] = tr[q + 2]; tr[q + 2] = tmp; }
                m.triangles = tr;
                m.RecalculateNormals();
            }
            m.RecalculateBounds();

            var go = new GameObject("Kır eteği (3D)");
            go.transform.SetParent(parent, false);
            go.transform.position = new Vector3(0f, 0f, 0.012f);   // kenarda kır zeminiyle aynı seviye
            go.AddComponent<MeshFilter>().sharedMesh = m;
            var mr = go.AddComponent<MeshRenderer>();
            mr.sharedMaterial = malzeme;
            mr.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            mr.receiveShadows = true;
            mr.sortingOrder = -21;

            // En uç durumda bile boşluk lacivert değil koyu çimen görünsün
            var cam = Camera.main;
            if (cam != null) cam.backgroundColor = new Color(0.16f, 0.21f, 0.13f);
            return go;
        }

        /// <summary>Mevsim değişince (City3D) eteğin dokusu da değişir.</summary>
        public static void Mevsim(CityMap map, int durum)
        {
            if (malzeme == null || ew <= 0f) return;
            if (dokular[durum] == null) dokular[durum] = Doku(map, durum);
            DokuAta(dokular[durum]);
        }

        public static void Islak(float islak)
        {
            if (malzeme != null && malzeme.HasProperty("_BaseColor"))
                malzeme.SetColor("_BaseColor", Color.white * Mathf.Lerp(1f, 0.8f, islak));
        }

        static void DokuAta(Texture2D t)
        {
            if (malzeme == null || t == null) return;
            malzeme.mainTexture = t;
            if (malzeme.HasProperty("_BaseMap")) malzeme.SetTexture("_BaseMap", t);
        }

        static Texture2D Doku(CityMap map, int durum)
        {
            int TW = 1536;
            int TH = Mathf.Clamp(Mathf.RoundToInt(TW * eh / ew), 256, 2048);
            float sx = ew / TW, sy = eh / TH;
            var cA = City3D.KirCimRengi(durum, false);
            var cB = City3D.KirCimRengi(durum, true);
            // Tarla renkleri: şehrin kendi tarlalarından (yoksa sıcak toprak / ekin tonları), mevsime göre karıştırılır
            var renkler = new List<Color>();
            if (map != null)
                foreach (var f in map.Fields)
                {
                    if (renkler.Count >= 16) break;
                    renkler.Add(City3D.KirTarlaRengi(f.c, durum));
                }
            if (renkler.Count == 0)
                foreach (var c in new[] { new Color(0.78f, 0.68f, 0.40f), new Color(0.55f, 0.45f, 0.30f), new Color(0.48f, 0.62f, 0.30f), new Color(0.70f, 0.60f, 0.35f) })
                    renkler.Add(City3D.KirTarlaRengi(c, durum));

            var px = new Color32[TW * TH];
            for (int j = 0; j < TH; j++)
            {
                float wy = ey0 + (j + 0.5f) * sy;
                int gy = Mathf.FloorToInt(wy / HucreBoy);
                for (int i = 0; i < TW; i++)
                {
                    float wx = ex0 + (i + 0.5f) * sx;
                    float n1 = Mathf.PerlinNoise(wx * 0.07f + 31.7f, wy * 0.07f + 11.3f);
                    float n2 = Mathf.PerlinNoise(wx * 0.55f + 5.1f, wy * 0.55f + 77.9f);
                    var cim = Color.Lerp(cA, cB, n1) * (0.93f + 0.12f * n2);

                    // Voronoi: en yakın iki hücre noktası
                    int gx = Mathf.FloorToInt(wx / HucreBoy);
                    float d1 = 1e9f, d2 = 1e9f; int bx = 0, by = 0;
                    for (int oy = -1; oy <= 1; oy++)
                        for (int ox = -1; ox <= 1; ox++)
                        {
                            int cx = gx + ox, cy = gy + oy;
                            float px0 = (cx + 0.15f + 0.7f * Karma(cx, cy, 1)) * HucreBoy;
                            float py0 = (cy + 0.15f + 0.7f * Karma(cx, cy, 2)) * HucreBoy;
                            float ddx = wx - px0, ddy = wy - py0;
                            float d = ddx * ddx + ddy * ddy;
                            if (d < d1) { d2 = d1; d1 = d; bx = cx; by = cy; }
                            else if (d < d2) d2 = d;
                        }
                    float kenar = Mathf.Sqrt(d2) - Mathf.Sqrt(d1);
                    float tur = Karma(bx, by, 3);
                    Color c;
                    if (tur < 0.3f) c = cim;   // çayır
                    else
                    {
                        var fc = renkler[Mathf.FloorToInt(Karma(bx, by, 4) * renkler.Count) % renkler.Count];
                        float aci = Karma(bx, by, 5) * Mathf.PI;
                        float u = wx * Mathf.Cos(aci) + wy * Mathf.Sin(aci);
                        float serit = Mathf.Repeat(u / 1.1f, 1f) < 0.5f ? 0.92f : 1.03f;
                        c = fc * (serit * (0.94f + 0.1f * n2));
                    }
                    if (kenar < 0.45f) c = cim * 0.78f;   // tarla kenarında koyu çit izi
                    c.a = 1f;
                    px[j * TW + i] = c;
                }
            }
            var t = new Texture2D(TW, TH, TextureFormat.RGBA32, true)
            {
                name = "KirEtek_" + durum, wrapMode = TextureWrapMode.Clamp, filterMode = FilterMode.Trilinear, anisoLevel = 4
            };
            t.SetPixels32(px);
            t.Apply(true, true);
            return t;
        }
    }
}
