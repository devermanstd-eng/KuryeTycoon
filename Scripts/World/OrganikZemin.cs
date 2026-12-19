using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace KuryeTycoon
{
    /// <summary>
    /// Organik şehrin 3D zemini: ışık alan tek mesh ve bölgeye göre desenli doku. Düz renkli 2D kareler yerine:
    ///  • Ev mahalleleri, kampüs, park, kıyı: tonları dalgalanan çimen (bahçelerde çiçek beneği)
    ///  • Eski şehir ve meydan: Arnavut kaldırımı (derzli taşlar)
    ///  • Çarşı ve kule bölgesi: cadde önü kare taş döşeme, arka avlular çimenli
    ///  • Sanayi ve AVM: derzli beton
    ///  • Nehir yatağı: kum ve çamur; kıyılar eğimli iner (Arazi.NehirCukur)
    /// Bölgeler arası geçiş karelerin arasında yumuşak (dört komşu karenin deseni harmanlanır): basamak görünmez.
    /// Kilitli bölge solgun, kar ve ıslaklık dokuya işlenir (CityMap.RefreshColors → Renkle).
    /// </summary>
    public static class OrganikZemin
    {
        static int PikselKare = 24;     // bir kare (10 m) dokuda 24 piksel; büyük planda 20, çok büyük planda (u65: 144 × 134) 16:
                                        // doku 2304 × 2144 (≈ 4,9 milyon piksel; sınır 4096)
        const int MeshAdim = 4;          // mesh: kare başına 4×4 hücre (nehir kıyısı eğimi için)

        enum Desen { Cim, Bahce, Kaldirim, Plaka, Beton, Kum }

        static Texture2D doku;
        static Material malzeme;
        static Color32[] taban;          // desenli, kilit/kar uygulanmamış piksel
        static Color32[] boya;           // Renkle'nin çalışma dizisi (her boyamada yeniden ayrılmaz)
        static int tw, th;
        static int sonKilit = -1, sonKar = -1, sonIslak = -1, sonMevsim = -1, mevsimliAnahtar = -1;
        static Color32[] mevsimli;       // u78: mevsim rengi uygulanmış taban (mevsim değişince yeniden)
        static GameObject nesne;

        public static bool Var => nesne != null;

        // ------------------------------------------------------------------ u157: arka plan ön hesabı
        // Doku pikselleri (taban) ve mesh dizileri yalnız harita verisinden: şehir kurulurken binalarla aynı anda arka planda
        // hesaplanır (City3D.OnHesapBaslat), Kur yalnız Texture2D / Mesh / nesneyi yapar. Önceden ~0,4 sn ana iş parçacığında.
        class OnVeri
        {
            public int W, H, pk, tw, th;
            public Color32[] taban;
            public Vector3[] v; public Vector2[] uv; public int[] t;
        }
        static System.Threading.Tasks.Task<OnVeri> onGorev;

        /// <summary>u157: ön hesabı başlatır (ana iş parçacığında; ortak önbellekler burada ısınır).</summary>
        public static void OnHesapBaslat()
        {
            onGorev = null;
            if (!SehirPlani.Aktif) return;
            Isit();
            int W = CityMap.Width, H = CityMap.Height;
            onGorev = System.Threading.Tasks.Task.Run(() => Hesapla(W, H));
        }

        /// <summary>İş parçacıklarından önce ana iş parçacığında: tembel önbellekler ve zemin ayarı (Resources) ısınır.</summary>
        static void Isit() { Renk(Desen.Cim, 0f, 0f); Arazi.NehirCukur(0f, 0f); Arazi.Z(0f, 0f); SehirPlani.SafKir(0, 0); }

        static OnVeri Hesapla(int W, int H)
        {
            var o = new OnVeri { W = W, H = H };
            o.pk = W * H > 14000 ? 16 : W * H > 6500 ? 20 : 24;
            while (o.pk > 8 && Mathf.Max(W, H) * o.pk > 4096) o.pk -= 2;      // doku kenarı 4096'yı geçmesin
            o.taban = TabanHesapla(W, H, o.pk, out o.tw, out o.th);
            // Mesh: şehir dikdörtgeni, nehir yatağında çukur
            float x0 = -0.5f, y0 = -0.5f;
            int nx = W * MeshAdim, ny = H * MeshAdim;
            var v = new Vector3[(nx + 1) * (ny + 1)];
            var uv = new Vector2[v.Length];
            for (int j = 0; j <= ny; j++)
                for (int i = 0; i <= nx; i++)
                {
                    float x = x0 + (float)i / MeshAdim, y = y0 + (float)j / MeshAdim;
                    // Zemin 2D karelerin hemen üstünde (−Z yukarı), yolların altında
                    v[j * (nx + 1) + i] = new Vector3(x, y, Arazi.Z(x, y) - 0.0006f);
                    uv[j * (nx + 1) + i] = new Vector2((float)i / nx, (float)j / ny);
                }
            // Saf kır karelerinde (kare ve sekiz komşusu yolsuz, susuz kır: plan sürüm 2) şehir zemini yok: altta kır zemini,
            // tarlalar ve parseller görünür. Şehir zemini kentsel karelerin bir kare ötesine kadar uzanır.
            var tl = new List<int>(nx * ny * 6);
            for (int j = 0; j < ny; j++)
                for (int i = 0; i < nx; i++)
                {
                    int kx = Mathf.Clamp(Mathf.RoundToInt(x0 + (i + 0.5f) / MeshAdim), 0, W - 1);
                    int ky = Mathf.Clamp(Mathf.RoundToInt(y0 + (j + 0.5f) / MeshAdim), 0, H - 1);
                    if (SehirPlani.SafKir(kx, ky)) continue;
                    int a = j * (nx + 1) + i, b = a + 1, c = a + nx + 1, d = c + 1;
                    // Yüz −Z (yukarı) baksın
                    tl.Add(a); tl.Add(c); tl.Add(b);
                    tl.Add(b); tl.Add(c); tl.Add(d);
                }
            o.v = v; o.uv = uv; o.t = tl.ToArray();
            return o;
        }

        /// <summary>Zemin mesh'ini ve dokusunu kurar. parent: City3D kökü; ornek: binaların gölgelendiricisi.</summary>
        public static GameObject Kur(Transform parent, Material ornek)
        {
            if (!SehirPlani.Aktif) return null;
            int W = CityMap.Width, H = CityMap.Height;
            // u157: ön hesap (arka planda başladıysa sonucu; yoksa burada)
            OnVeri o = null;
            if (onGorev != null) { try { o = onGorev.Result; } catch (System.Exception e) { Debug.LogException(e); } onGorev = null; }
            if (o == null || o.W != W || o.H != H) { Isit(); o = Hesapla(W, H); }
            PikselKare = o.pk;
            DokuUret(o);
            City3D.Bolum(Dil.L("zemin: doku"));

            var sh = ornek != null ? ornek.shader : Shader.Find("Universal Render Pipeline/Lit");
            if (sh == null) sh = Shader.Find("Universal Render Pipeline/Lit");
            if (malzeme == null || malzeme.shader != sh)
            {
                malzeme = new Material(sh) { name = "OrganikZemin" };
                if (malzeme.HasProperty("_BaseColor")) malzeme.SetColor("_BaseColor", Color.white);
                if (malzeme.HasProperty("_Smoothness")) malzeme.SetFloat("_Smoothness", 0.05f);
                if (malzeme.HasProperty("_Metallic")) malzeme.SetFloat("_Metallic", 0f);
                // AnimeToon gibi fırça/sarmaşık özellikleri olan gölgelendiricide hepsi kapalı
                foreach (var ad in new[] { "_FircaGuc", "_TonFarki", "_Sarmasik", "_Cim", "_CatiFirca" })
                    if (malzeme.HasProperty(ad)) malzeme.SetFloat(ad, 0f);
            }
            malzeme.mainTexture = doku;
            if (malzeme.HasProperty("_BaseMap")) malzeme.SetTexture("_BaseMap", doku);

            // Mesh: şehir dikdörtgeni, nehir yatağında çukur (diziler ön hesapta)
            var t = o.t;
            var mesh = new Mesh { name = "OrganikZemin", indexFormat = IndexFormat.UInt32 };
            mesh.vertices = o.v;
            mesh.uv = o.uv;
            mesh.triangles = t;
            mesh.RecalculateNormals();
            var nr = mesh.normals;
            if (nr.Length > 0 && nr[nr.Length / 2].z > 0f)
            {
                // Sarım ters çıktıysa çevir
                for (int q = 0; q < t.Length; q += 3) { int tmp = t[q + 1]; t[q + 1] = t[q + 2]; t[q + 2] = tmp; }
                mesh.triangles = t;
                mesh.RecalculateNormals();
            }
            mesh.RecalculateBounds();

            City3D.Bolum(Dil.L("zemin: mesh"));
            if (nesne != null) Object.Destroy(nesne);
            nesne = new GameObject("Şehir zemini (3D)");
            nesne.transform.SetParent(parent, false);
            nesne.AddComponent<MeshFilter>().sharedMesh = mesh;
            var mr = nesne.AddComponent<MeshRenderer>();
            mr.sharedMaterial = malzeme;
            mr.shadowCastingMode = ShadowCastingMode.Off;
            mr.receiveShadows = true;
            mr.sortingOrder = 0;
            sonKilit = sonKar = sonIslak = -1;
            if (CityMap.I != null) Renkle(CityMap.I);
            return nesne;
        }

        // ------------------------------------------------------------------ doku

        static float Hash(int x, int y, int s)
        {
            unchecked
            {
                uint h = (uint)(x * 73856093) ^ (uint)(y * 19349663) ^ (uint)(s * 83492791);
                h ^= h >> 13; h *= 0x5bd1e995; h ^= h >> 15;
                return (h & 0xFFFF) / 65535f;
            }
        }

        static Desen KareDeseni(int x, int y)
        {
            if (CityMap.WaterAt(x, y)) return Desen.Kum;
            if (SehirPlani.RayKaresi(x, y)) return Desen.Kum;        // demiryolu şeridi, peron çevresi: cüruf / çakıl (çim bitmez)
            var z = DuzBolge(x, y);
            bool on = OnCephe(x, y);
            switch (z)
            {
                case Zone.Houses: return Desen.Bahce;
                case Zone.Campus: return on ? Desen.Plaka : Desen.Cim;
                case Zone.Park: case Zone.River: case Zone.Country: return Desen.Cim;
                case Zone.OldTown: case Zone.Plaza: return Desen.Kaldirim;
                case Zone.Mixed: case Zone.HighRise: return on ? Desen.Plaka : Desen.Cim;
                case Zone.Warehouse: case Zone.Mall: return Desen.Beton;
                default: return Desen.Cim;
            }
        }

        /// <summary>Çayır çimi için karenin çim ağırlığı (0–1): çimen ve bahçe 1, sert zemin 0. Bkz. Cim.</summary>
        public static float CimAgirligi(int x, int y)
        {
            switch (KareDeseni(x, y))
            {
                case Desen.Cim: return 1f;
                case Desen.Bahce: return 1f;
                default: return 0f;
            }
        }

        static bool OnCephe(int x, int y)
        {
            for (int dx = -1; dx <= 1; dx++)
                for (int dy = -1; dy <= 1; dy++)
                    if ((dx != 0 || dy != 0) && CityMap.RoadAt(x + dx, y + dy)) return true;
            return CityMap.RoadAt(x, y);
        }

        static bool BinaBolgesi(Zone z) =>
            z == Zone.OldTown || z == Zone.Mixed || z == Zone.HighRise || z == Zone.Houses || z == Zone.Campus || z == Zone.Warehouse || z == Zone.Mall;

        /// <summary>City3D.BinaBolgesi ile aynı düzleme (5×5 çoğunluk): zemin deseni binalarla uyuşsun.</summary>
        static Zone DuzBolge(int x, int y)
        {
            var z = CityMap.ZoneOf(x, y);
            if (!BinaBolgesi(z)) return z;
            if (SehirPlani.Surum >= 2) return z;      // plan sürüm 2: bölgeler bütün, düzleme yok (City3D.BinaBolgesi gibi)
            var say = new int[16];
            for (int dx = -2; dx <= 2; dx++)
                for (int dy = -2; dy <= 2; dy++)
                {
                    var zz = CityMap.ZoneOf(x + dx, y + dy);
                    if (!BinaBolgesi(zz)) continue;
                    say[(int)zz] += (dx == 0 && dy == 0) ? 2 : 1;
                }
            int en = (int)z;
            for (int i = 0; i < say.Length; i++) if (say[i] > say[en]) en = i;
            return (Zone)en;
        }

        /// <summary>"Oyunda pastel zemin" (AtolyeAyari): Bina Atölyesi'nin zemin paleti; iri, yumuşak lekeler, derz yok.</summary>
        static Color PastelRenk(Desen d, float wx, float wy)
        {
            float n1 = Mathf.PerlinNoise(wx * 0.8f + 3.1f, wy * 0.8f + 9.7f);
            float n2 = Mathf.PerlinNoise(wx * 3.1f + 1.7f, wy * 3.1f + 4.4f);
            float leke = n1 > 0.58f ? 1f : n2 > 0.7f ? 0.5f : 0f;        // basamaklı: suluboya lekesi gibi
            if (AtolyeKurucu.YeniPalet) return YeniRenk(d, wx, wy, leke);
            switch (d)
            {
                case Desen.Cim:
                case Desen.Bahce:
                {
                    var c = Color.Lerp(new Color(0.749f, 0.878f, 0.659f), new Color(0.682f, 0.827f, 0.588f), leke);
                    if (d == Desen.Bahce)
                    {
                        int cx = Mathf.FloorToInt(wx * 14f), cy = Mathf.FloorToInt(wy * 14f);
                        float h = Hash(cx, cy, 5);
                        if (h > 0.985f) c = Hash(cx, cy, 6) < 0.5f ? new Color(0.91f, 0.38f, 0.48f) : new Color(0.96f, 0.78f, 0.29f);
                    }
                    return c;
                }
                case Desen.Kaldirim: return Color.Lerp(new Color(0.851f, 0.796f, 0.714f), new Color(0.796f, 0.733f, 0.639f), leke);
                case Desen.Plaka: return Color.Lerp(new Color(0.902f, 0.875f, 0.816f), new Color(0.847f, 0.816f, 0.749f), leke);
                case Desen.Beton: return Color.Lerp(new Color(0.84f, 0.83f, 0.80f), new Color(0.78f, 0.77f, 0.75f), leke);
                default: return Color.Lerp(new Color(0.851f, 0.753f, 0.604f), new Color(0.769f, 0.651f, 0.486f), leke);
            }
        }

        /// <summary>
        /// u249 (deneme, yeni görünüm): temiz, açık zemin. Kaldırım ve taş döşeme pembe-bej yerine açık krem / taş grisi
        /// (gölgeler üstünde net okunur), çimen daha taze ve doygun.
        /// </summary>
        static Color YeniRenk(Desen d, float wx, float wy, float leke)
        {
            switch (d)
            {
                case Desen.Cim:
                case Desen.Bahce:
                {
                    var c = Color.Lerp(new Color(0.63f, 0.81f, 0.44f), new Color(0.56f, 0.75f, 0.39f), leke);
                    if (d == Desen.Bahce)
                    {
                        int cx = Mathf.FloorToInt(wx * 14f), cy = Mathf.FloorToInt(wy * 14f);
                        float h = Hash(cx, cy, 5);
                        if (h > 0.985f) c = Hash(cx, cy, 6) < 0.5f ? new Color(0.93f, 0.40f, 0.47f) : new Color(0.98f, 0.82f, 0.30f);
                    }
                    // u316: şehrin kenarındaki çimen kırın çimenine geçer. Şehir zemini kentsel karelerin bir kare ötesine kadar
                    // uzanır; açık limon yeşili çimen koyu kır çimeninin üstünde kare kare basamaklı bir şerit çiziyordu.
                    float k = KirGecisi(wx, wy);
                    if (k > 0f)
                    {
                        float n = Mathf.PerlinNoise(wx * 0.9f + 3.1f, wy * 0.9f + 9.7f);
                        c = Color.Lerp(c, Color.Lerp(new Color(0.40f, 0.53f, 0.27f), new Color(0.51f, 0.62f, 0.33f), n), k);
                    }
                    return c;
                }
                // u316: döşemeler ~%10 koyu ve biraz daha sıcak: 0,85–0,90'lık zemin güneşte 1'i aşıp parlıyor, yakın planda
                // ekranın yarısını kaplayan meydan "soluk / buğulu" görünüyordu (binalar ve gölgeler zeminden ayrılmıyordu)
                case Desen.Kaldirim: return Color.Lerp(new Color(0.80f, 0.71f, 0.58f), new Color(0.75f, 0.66f, 0.54f), leke);
                case Desen.Plaka: return Color.Lerp(new Color(0.82f, 0.76f, 0.66f), new Color(0.77f, 0.71f, 0.62f), leke);
                case Desen.Beton: return Color.Lerp(new Color(0.77f, 0.73f, 0.67f), new Color(0.72f, 0.68f, 0.62f), leke);   // u254: soğuk gri → sıcak taş
                default: return Color.Lerp(new Color(0.84f, 0.75f, 0.58f), new Color(0.78f, 0.69f, 0.52f), leke);
            }
        }

        /// <summary>
        /// u316: kentsel karelere uzaklığa göre kır geçişi (0 şehirde, 1 kır kenarında). Uzaklık dört komşu karenin arasında
        /// yumuşak (iki doğrusal): geçiş kare kare basamak yapmasın. İş parçacığında çalışır (yalnız plan verisini okur).
        /// </summary>
        static float KirGecisi(float wx, float wy)
        {
            int x0 = Mathf.FloorToInt(wx), y0 = Mathf.FloorToInt(wy);
            float fx = wx - x0, fy = wy - y0;
            float a = SehirPlani.KentUzakligi(x0, y0), b = SehirPlani.KentUzakligi(x0 + 1, y0);
            float c = SehirPlani.KentUzakligi(x0, y0 + 1), d = SehirPlani.KentUzakligi(x0 + 1, y0 + 1);
            float u = Mathf.Lerp(Mathf.Lerp(a, b, fx), Mathf.Lerp(c, d, fx), fy);
            return Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(0.35f, 1.1f, u));
        }

        static Color Renk(Desen d, float wx, float wy)
        {
            if (AtolyeAyari.PastelZemin) return PastelRenk(d, wx, wy);
            switch (d)
            {
                case Desen.Cim:
                case Desen.Bahce:
                {
                    float n1 = Mathf.PerlinNoise(wx * 0.9f + 3.1f, wy * 0.9f + 9.7f);
                    float n2 = Mathf.PerlinNoise(wx * 5.3f + 1.7f, wy * 5.3f + 4.4f);
                    var a = d == Desen.Bahce ? new Color(0.43f, 0.62f, 0.29f) : new Color(0.47f, 0.66f, 0.32f);
                    var b = d == Desen.Bahce ? new Color(0.55f, 0.71f, 0.35f) : new Color(0.58f, 0.74f, 0.38f);
                    var c = Color.Lerp(a, b, n1) * (0.92f + 0.14f * n2);
                    if (d == Desen.Bahce)
                    {
                        // Bahçe çiçekleri ve çit dibi koyu çimen
                        int cx = Mathf.FloorToInt(wx * 14f), cy = Mathf.FloorToInt(wy * 14f);
                        float h = Hash(cx, cy, 5);
                        if (h > 0.985f) c = Hash(cx, cy, 6) < 0.5f ? new Color(0.93f, 0.45f, 0.48f) : new Color(0.97f, 0.87f, 0.42f);
                    }
                    return c;
                }
                case Desen.Kaldirim:
                {
                    // Arnavut kaldırımı: sıra sıra kaydırılmış küçük taşlar, koyu derz
                    const float S = 0.075f;
                    float v = wy / S;
                    int row = Mathf.FloorToInt(v);
                    float u = wx / S + (row % 2 == 0 ? 0f : 0.5f);
                    int col = Mathf.FloorToInt(u);
                    float fu = u - col, fv = v - row;
                    float kenar = Mathf.Min(Mathf.Min(fu, 1f - fu), Mathf.Min(fv, 1f - fv));
                    float h = Hash(col, row, 11);
                    var tas = Color.Lerp(new Color(0.72f, 0.66f, 0.58f), new Color(0.82f, 0.77f, 0.68f), h);
                    tas *= 0.94f + 0.1f * Mathf.PerlinNoise(wx * 1.3f, wy * 1.3f);
                    return kenar < 0.12f ? tas * 0.72f : tas;
                }
                case Desen.Plaka:
                {
                    // Büyük kare taş döşeme, ince derz
                    const float S = 0.16f;
                    float u = wx / S, v = wy / S;
                    int cu = Mathf.FloorToInt(u), cv = Mathf.FloorToInt(v);
                    float fu = u - cu, fv = v - cv;
                    float kenar = Mathf.Min(Mathf.Min(fu, 1f - fu), Mathf.Min(fv, 1f - fv));
                    float h = Hash(cu, cv, 21);
                    var tas = Color.Lerp(new Color(0.78f, 0.76f, 0.71f), new Color(0.86f, 0.84f, 0.79f), h);
                    return kenar < 0.05f ? tas * 0.8f : tas;
                }
                case Desen.Beton:
                {
                    float n = Mathf.PerlinNoise(wx * 2.1f + 7f, wy * 2.1f + 3f);
                    var c = Color.Lerp(new Color(0.60f, 0.60f, 0.58f), new Color(0.70f, 0.70f, 0.67f), n);
                    float fu = Mathf.Repeat(wx, 0.5f), fv = Mathf.Repeat(wy, 0.5f);
                    if (fu < 0.012f || fv < 0.012f) c *= 0.82f;
                    if (Mathf.PerlinNoise(wx * 0.7f + 50f, wy * 0.7f) > 0.72f) c *= 0.9f;   // yağ lekesi
                    return c;
                }
                default:
                {
                    // Nehir yatağı: kum ve çamur
                    float n = Mathf.PerlinNoise(wx * 3f + 11f, wy * 3f + 17f);
                    return Color.Lerp(new Color(0.56f, 0.50f, 0.38f), new Color(0.68f, 0.62f, 0.47f), n);
                }
            }
        }

        static void DokuUret(OnVeri o)
        {
            tw = o.tw; th = o.th;
            taban = o.taban;
            mevsimliAnahtar = -1; sonMevsim = -1; sonKilit = -1;      // u78: yeni doku: mevsim rengi ve boyama yeniden
            if (doku == null || doku.width != tw || doku.height != th)
            {
                if (doku != null) Object.Destroy(doku);
                doku = new Texture2D(tw, th, TextureFormat.RGBA32, true) { name = "OrganikZeminDokusu", wrapMode = TextureWrapMode.Clamp, filterMode = FilterMode.Trilinear, anisoLevel = 4 };
            }
        }

        /// <summary>Doku pikselleri (iş parçacığından çağrılabilir: Unity nesnesi kullanmaz).</summary>
        static Color32[] TabanHesapla(int W, int H, int PikselKare, out int tw, out int th)
        {
            tw = W * PikselKare; th = H * PikselKare;
            var desen = new Desen[W, H];
            var kilit = new float[W, H];
            for (int x = 0; x < W; x++)
                for (int y = 0; y < H; y++) desen[x, y] = KareDeseni(x, y);
            var taban = new Color32[tw * th];
            // Saf kır kareleri (kare ve sekiz komşusu yolsuz, susuz kır) zemin mesh'inde yok: dört komşu karesi de saf kır olan
            // pikseller hesaplanmaz (büyük planda dikdörtgenin ~%40'ı); alfa 0 ile işaretlenir, Renkle de atlar.
            var saf = new bool[W, H];
            for (int x = 0; x < W; x++)
                for (int y = 0; y < H; y++) saf[x, y] = SehirPlani.SafKir(x, y);
            var bosRenk = new Color32(128, 172, 88, 0);
            // u139: satırlar çekirdeklere dağılır (büyük planda ~4 bin × 4 bin piksel: açılışta ~3 sn sürüyordu). Satırlar
            // birbirinden bağımsız; ortak önbellekler (nehir uzaklığı, zemin ayarı) önce ısınmış olmalı (Isit).
            int TW = tw, PK = PikselKare;
            var tb0 = taban;
            System.Threading.Tasks.Parallel.For(0, th, j =>
            {
                var agirlik = new float[6];
                float wy = -0.5f + (j + 0.5f) / PK;
                for (int i = 0; i < TW; i++)
                {
                    float wx = -0.5f + (i + 0.5f) / PK;
                    // Dört komşu karenin ağırlıkları (kare merkezleri tam sayıda), kenara yakın daha keskin geçiş
                    float gx = Mathf.Clamp(wx, 0f, W - 1.0001f), gy = Mathf.Clamp(wy, 0f, H - 1.0001f);
                    int ix = Mathf.FloorToInt(gx), iy = Mathf.FloorToInt(gy);
                    if (saf[ix, iy] && saf[ix + 1, iy] && saf[ix, iy + 1] && saf[ix + 1, iy + 1]) { tb0[j * TW + i] = bosRenk; continue; }
                    float fx = Yumusat(gx - ix), fy = Yumusat(gy - iy);
                    for (int q = 0; q < 6; q++) agirlik[q] = 0f;
                    agirlik[(int)desen[ix, iy]] += (1 - fx) * (1 - fy);
                    agirlik[(int)desen[ix + 1, iy]] += fx * (1 - fy);
                    agirlik[(int)desen[ix, iy + 1]] += (1 - fx) * fy;
                    agirlik[(int)desen[ix + 1, iy + 1]] += fx * fy;
                    Color c = Color.black;
                    float top = 0f;
                    for (int q = 0; q < 6; q++)
                    {
                        if (agirlik[q] < 0.02f) continue;
                        c += Renk((Desen)q, wx, wy) * agirlik[q];
                        top += agirlik[q];
                    }
                    c /= Mathf.Max(0.001f, top);
                    // Nehir kıyısında ıslak, koyu toprak bandı
                    float cuk = Arazi.NehirCukur(wx, wy);
                    if (cuk > 0.05f && cuk < 0.95f) c = Color.Lerp(c, new Color(0.42f, 0.40f, 0.30f), Mathf.Sin(cuk * Mathf.PI) * 0.45f);
                    c.a = 1f;
                    tb0[j * TW + i] = c;
                }
            });
            return taban;
        }

        static float Yumusat(float f)
        {
            // Kare ortasında saf desen, kenarda dar geçiş
            return Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(0.3f, 0.7f, f));
        }

        // ------------------------------------------------------------------ kilit, kar, ıslaklık

        /// <summary>Kilitli bölgeleri soldurur, kar ve ıslaklığı uygular (değiştiyse). CityMap.RefreshColors çağırır.</summary>
        /// <summary>
        /// (u78) Çimen pikselinin mevsimdeki rengi: sonbaharda örnek dioramadaki gibi kuru altın ile zeytin yeşili lekeler ve
        /// dökülmüş turuncu yaprak benekleri; yaz sonunda saman sarısı; kışın solgun. Taş, beton, kum olduğu gibi kalır.
        /// </summary>
        static Color MevsimRengi(Color c, float wx, float wy, float son, float kurak, float kis)
        {
            float yesil = Mathf.Clamp01((c.g - Mathf.Max(c.r, c.b)) * 6f);
            if (yesil <= 0.01f) return c;
            float leke = Mathf.PerlinNoise(wx * 6f + 3f, wy * 6f + 9f);
            float ince = Mathf.PerlinNoise(wx * 27f, wy * 27f + 4f);
            var kuru = Color.Lerp(new Color(0.60f, 0.52f, 0.29f), new Color(0.74f, 0.63f, 0.35f), ince);
            var cimen = Color.Lerp(new Color(0.40f, 0.47f, 0.20f), new Color(0.52f, 0.57f, 0.26f), ince);
            var sonR = Color.Lerp(kuru, cimen, Mathf.SmoothStep(0f, 1f, (leke - 0.40f) * 3f));
            if (Mathf.PerlinNoise(wx * 21f + 11f, wy * 21f) > 0.74f) sonR = Color.Lerp(sonR, new Color(0.88f, 0.48f, 0.14f), 0.6f);
            var r = Color.Lerp(c, sonR, son * 0.9f * yesil);
            r = Color.Lerp(r, Color.Lerp(c, new Color(0.74f, 0.68f, 0.40f), 0.5f), kurak * 0.6f * yesil);
            r = Color.Lerp(r, Color.Lerp(c, new Color(0.56f, 0.55f, 0.42f), 0.55f), kis * 0.7f * yesil);
            return r;
        }

        public static void Renkle(CityMap map)
        {
            if (doku == null || taban == null || map == null) return;
            int kilit = map.UnlockLevel;
            int kar = Mathf.RoundToInt(map.KarMiktari * 8f);
            int islak = Mathf.RoundToInt(map.Islaklik * 4f);
            // u78: mevsim (örnek dioramadaki gibi sonbaharda çimen kuru altın-zeytin lekeli, dökülmüş yaprak benekli)
            var w = KirDurum.Agirliklar();
            float son = w[KirDurum.Sonbahar], kurak = w[KirDurum.Kurak], kis = w[KirDurum.Kis];
            int mevsim = Mathf.RoundToInt(son * 10f) * 400 + Mathf.RoundToInt(kurak * 10f) * 20 + Mathf.RoundToInt(kis * 10f);
            if (kilit == sonKilit && kar == sonKar && islak == sonIslak && mevsim == sonMevsim) return;
            sonKilit = kilit; sonKar = kar; sonIslak = islak; sonMevsim = mevsim;
            son = Mathf.Round(son * 10f) / 10f; kurak = Mathf.Round(kurak * 10f) / 10f; kis = Mathf.Round(kis * 10f) / 10f;
            bool mevsimVar = son + kurak + kis > 0.05f;
            // mevsimli taban yalnız mevsim değişince hesaplanır (kar, ıslaklık, kilit değişiminde yeniden gürültü hesaplanmasın)
            if (mevsimVar && (mevsimli == null || mevsimli.Length != taban.Length || mevsimliAnahtar != mevsim))
            {
                if (mevsimli == null || mevsimli.Length != taban.Length) mevsimli = new Color32[taban.Length];
                mevsimliAnahtar = mevsim;
                // u139: satırlar çekirdeklere dağılır (mevsim değişince oyun takılmasın)
                int TW = tw, PK = PikselKare;
                var tb0 = taban; var ms = mevsimli;
                float s0 = son, k0 = kurak, kis0 = kis;
                System.Threading.Tasks.Parallel.For(0, th, j =>
                {
                    float my = -0.5f + (j + 0.5f) / PK;
                    for (int i = 0; i < TW; i++)
                    {
                        var tb = tb0[j * TW + i];
                        if (tb.a == 0) { ms[j * TW + i] = tb; continue; }
                        float mx = -0.5f + (i + 0.5f) / PK;
                        Color mc = MevsimRengi(tb, mx, my, s0, k0, kis0);
                        mc.a = 1f;
                        ms[j * TW + i] = mc;
                    }
                });
            }
            var kaynak = mevsimVar ? mevsimli : taban;
            int W = CityMap.Width, H = CityMap.Height;
            var kilitli = new float[W, H];
            for (int x = 0; x < W; x++)
                for (int y = 0; y < H; y++) kilitli[x, y] = map.IsUnlocked(x, y) ? 0f : 1f;
            float karA = kar / 8f * 0.85f, islakA = islak / 4f * 0.3f;
            if (boya == null || boya.Length != taban.Length) boya = new Color32[taban.Length];
            var px = boya;
            var karRenk = new Color(0.93f, 0.95f, 0.98f);
            // u139: satırlar çekirdeklere dağılır (bölge açılınca, kar ve ıslaklıkta oyun takılmasın)
            int TW2 = tw, PK2 = PikselKare;
            var tbA = taban;
            System.Threading.Tasks.Parallel.For(0, th, j =>
            {
                float wy = -0.5f + (j + 0.5f) / PK2;
                float gy = Mathf.Clamp(wy, 0f, H - 1.0001f);
                int iy = Mathf.FloorToInt(gy);
                float fy = Yumusat(gy - iy);
                for (int i = 0; i < TW2; i++)
                {
                    var tb = tbA[j * TW2 + i];
                    if (tb.a == 0) { tb.a = 255; px[j * TW2 + i] = tb; continue; }      // saf kır: zemin mesh'i burayı çizmez
                    float wx = -0.5f + (i + 0.5f) / PK2;
                    float gx = Mathf.Clamp(wx, 0f, W - 1.0001f);
                    int ix = Mathf.FloorToInt(gx);
                    float fx = Yumusat(gx - ix);
                    float kl = Mathf.Lerp(Mathf.Lerp(kilitli[ix, iy], kilitli[ix + 1, iy], fx), Mathf.Lerp(kilitli[ix, iy + 1], kilitli[ix + 1, iy + 1], fx), fy);
                    Color c = kaynak[j * TW2 + i];
                    if (islakA > 0f) c = Color.Lerp(c, new Color(c.r * 0.62f, c.g * 0.66f, c.b * 0.78f + 0.04f), islakA);
                    if (karA > 0f) c = Color.Lerp(c, karRenk, karA);
                    if (kl > 0.001f) c = Color.Lerp(c, CityMap.LockedTint(c), kl);
                    c.a = 1f;
                    px[j * TW2 + i] = c;
                }
            });
            doku.SetPixels32(px);
            doku.Apply(true);
        }
    }
}
