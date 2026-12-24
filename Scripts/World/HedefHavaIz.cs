using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace KuryeTycoon
{
    /// <summary>
    /// Hedef şehirde hava izlerinin yer bilgisi (HedefHava.hlsl okur) ve araçların silecekleri. Yalnız görüntü.
    ///  • İz dokusu (_HH_Iz): kameranın gördüğü alanın yukarıdan haritası: tekerlek izi (canlı trafiğin gerçek şeritleri), şeride
    ///    yakınlık (bordür dibi, kürünmüş kar), ağaç altı (yaprak döküntüsü), su giderleri. Tek mesh, alan değişince yeniden çizilir.
    ///  • Nehir dokusu (_HH_Nehir): kıyıya uzaklık (kıyı buzu), nehre yakınlık (sis), arazinin kaba yüksekliği (yere yakın sis). Bir kez.
    ///  • Silecekler: yakındaki trafik araçlarının ön camı modelin cam üçgenlerinden bulunur; yağmur ve karda iki kol sallanır.
    /// Hava olayı yokken hiçbir şey çizilmez.
    /// </summary>
    public class HedefHavaIz : MonoBehaviour
    {
        const float M = 14f;
        const float SeritYari = 6f;            // şerit yakınlığının genişliği (m)
        const float EnAzBoy = 5f, EnCokBoy = 220f;   // iz alanı (kare)

        static readonly int IzId = Shader.PropertyToID("_HH_Iz"), IzYerId = Shader.PropertyToID("_HH_IzYer"), IzCizId = Shader.PropertyToID("_HH_IzCiz"),
            NehirId = Shader.PropertyToID("_HH_Nehir"), NehirYerId = Shader.PropertyToID("_HH_NehirYer");

        Mesh mesh;
        Material mat;
        RenderTexture rt;
        Texture2D nehir;
        CommandBuffer cb;
        Vector3 alan;                          // çizili alan: sol alt x, y, boy (kare)
        bool cizili;

        /// <summary>Şehir kurulunca (City3D). Eskisi şehirle birlikte silinir.</summary>
        public static void Kur(Transform ust)
        {
            if (!HedefSehir.Acik) return;
            var go = new GameObject("Hedef hava izleri");
            go.transform.SetParent(ust, false);
            go.AddComponent<HedefHavaIz>();
        }

        void Awake()
        {
            Shader.SetGlobalVector(IzYerId, Vector4.zero);
            Shader.SetGlobalVector(NehirYerId, Vector4.zero);
            NehirKur();
            var sh = Shader.Find("KuryeTycoon/HedefIz");
            if (sh == null || !sh.isSupported)
            {
                Debug.LogWarning("Kurye Tycoon · hava izleri: KuryeTycoon/HedefIz bulunamadı ya da derlenmedi; tekerlek izi ve yaprak döküntüsü yok.");
                return;
            }
            mat = new Material(sh) { hideFlags = HideFlags.HideAndDontSave };
            MeshKur();
            cb = new CommandBuffer { name = "Hedef hava izleri" };
        }

        void OnDestroy()
        {
            Shader.SetGlobalVector(IzYerId, Vector4.zero);
            Shader.SetGlobalVector(NehirYerId, Vector4.zero);
            if (mesh != null) Destroy(mesh);
            if (mat != null) Destroy(mat);
            if (nehir != null) Destroy(nehir);
            if (rt != null) { rt.Release(); Destroy(rt); }
            if (cb != null) cb.Release();
            if (kolMesh != null) Destroy(kolMesh);
            if (kolMat != null) Destroy(kolMat);
        }

        // ---------------------------------------------------------------- iz mesh'i

        void MeshKur()
        {
            var v = new List<Vector3>(120000);
            var u = new List<Vector3>(120000);
            var t = new List<int>(180000);
            int serit = 0, agac = 0, gider = 0;
            foreach (var (p, kavsak) in HedefTrafik.SeritCizgileri())
            {
                float guc = kavsak ? 0.22f : 1f;       // kavşağın içinde izler birbirini ezer: silik
                if (p.Length < 2) continue;
                serit++;
                for (int i = 0; i < p.Length; i++)
                {
                    var d = (p[Mathf.Min(i + 1, p.Length - 1)] - p[Mathf.Max(i - 1, 0)]).normalized;
                    var n = new Vector2(-d.y, d.x) * (SeritYari / M);
                    int k = v.Count;
                    v.Add(p[i] - n); v.Add(p[i] + n);
                    u.Add(new Vector3(-SeritYari, guc, 0f)); u.Add(new Vector3(SeritYari, guc, 0f));
                    if (i == 0) continue;
                    t.Add(k - 2); t.Add(k - 1); t.Add(k + 1); t.Add(k - 2); t.Add(k + 1); t.Add(k);
                }
            }
            void Kare(Vector2 o, Vector2 x, Vector2 y, float tur)
            {
                int k = v.Count;
                v.Add(o - x - y); v.Add(o + x - y); v.Add(o + x + y); v.Add(o - x + y);
                u.Add(new Vector3(-1f, -1f, tur)); u.Add(new Vector3(1f, -1f, tur)); u.Add(new Vector3(1f, 1f, tur)); u.Add(new Vector3(-1f, 1f, tur));
                t.Add(k); t.Add(k + 1); t.Add(k + 2); t.Add(k); t.Add(k + 2); t.Add(k + 3);
            }
            void Ekle(int sablon, float x, float y, float aci, float olcek)
            {
                var s = HedefSehir.SablonBilgisi(sablon);
                if (s == null) return;
                var o = new Vector2(x, y);
                if (s.ad.StartsWith("agac", System.StringComparison.Ordinal))
                {
                    float r = Mathf.Clamp(Mathf.Max(s.en, s.derin) * 0.75f, 2.5f, 8f) * olcek / M;
                    Kare(o, new Vector2(r, 0f), new Vector2(0f, r), 1f);
                    agac++;
                }
                else if (s.ad.StartsWith("b_yer_izgara", System.StringComparison.Ordinal))
                {
                    // uzun kenarı bordür boyunca (şablonun x'i): su oradan akar
                    float a = (aci - 90f) * Mathf.Deg2Rad;
                    var boyuna = new Vector2(Mathf.Cos(a), Mathf.Sin(a));
                    Kare(o, new Vector2(-boyuna.y, boyuna.x) * (0.30f / M), boyuna * (4.2f / M), 2f);
                    gider++;
                }
            }
            if (HedefSehir.Yerler != null) foreach (var y in HedefSehir.Yerler) Ekle(y.sablon, y.x, y.y, y.aci, y.olcek);
            if (HedefSehir.KirAgaclari != null) foreach (var a in HedefSehir.KirAgaclari) Ekle(a.sablon, a.x, a.y, a.aci, a.olcek);
            mesh = new Mesh { name = "Hava izleri", indexFormat = IndexFormat.UInt32 };
            mesh.SetVertices(v);
            mesh.SetUVs(0, u);
            mesh.SetTriangles(t, 0);
            mesh.UploadMeshData(true);
            Debug.Log($"Kurye Tycoon · hava izleri: {serit} şerit, {agac} ağaç, {gider} gider");
        }

        // ---------------------------------------------------------------- nehir ve arazi dokusu

        void NehirKur()
        {
            if (!HedefSehir.NehirVerisi(out var m, out float x0, out float y0, out float adim, out int en, out int boy)) return;
            int n = en * boy;
            var su = new float[n];
            var h = new float[n];
            for (int j = 0; j < boy; j++)
                for (int i = 0; i < en; i++)
                {
                    int k = j * en + i;
                    su[k] = m[k] > 128 ? 1f : 0f;
                    h[k] = HedefSehir.Yukseklik(x0 + i * adim, y0 + j * adim) * M;
                }
            float kare = 1f / adim;                       // bir karedeki örnek
            Bulandir(su, en, boy, Mathf.RoundToInt(kare * 1.8f));
            Bulandir(su, en, boy, Mathf.RoundToInt(kare * 1.0f));
            Bulandir(h, en, boy, Mathf.RoundToInt(kare * 1.0f));
            var px = new Color32[n];
            for (int k = 0; k < n; k++)
                px[k] = new Color32(m[k], (byte)(Mathf.Clamp01(su[k] * 1.8f) * 255f), (byte)Mathf.Clamp(h[k] * 5f, 0f, 255f), 255);
            nehir = new Texture2D(en, boy, TextureFormat.RGBA32, false, true) { name = "Nehir (hava)", wrapMode = TextureWrapMode.Clamp, filterMode = FilterMode.Bilinear };
            nehir.SetPixels32(px);
            nehir.Apply(false, true);
            Shader.SetGlobalTexture(NehirId, nehir);
            // örnek (i, j) pikselin ortasında: u = (x - x0) / (en * adim) + yarım piksel
            float bx = en * adim * M, by = boy * adim * M;
            Shader.SetGlobalVector(NehirYerId, new Vector4((x0 - adim * 0.5f) * M, (y0 - adim * 0.5f) * M, 1f / bx, 1f / by));
        }

        /// <summary>Kutu bulanıklığı (iki yönde), yerinde.</summary>
        static void Bulandir(float[] a, int en, int boy, int r)
        {
            if (r < 1) return;
            var s = new float[Mathf.Max(en, boy)];
            for (int yon = 0; yon < 2; yon++)
            {
                int uzun = yon == 0 ? en : boy, kisa = yon == 0 ? boy : en, adim = yon == 0 ? 1 : en, satir = yon == 0 ? en : 1;
                for (int j = 0; j < kisa; j++)
                {
                    int b = j * satir;
                    for (int i = 0; i < uzun; i++) s[i] = a[b + i * adim];
                    float top = 0f;
                    int say = 0;
                    for (int i = 0; i < Mathf.Min(r, uzun); i++) { top += s[i]; say++; }
                    for (int i = 0; i < uzun; i++)
                    {
                        if (i + r < uzun) { top += s[i + r]; say++; }
                        if (i - r - 1 >= 0) { top -= s[i - r - 1]; say--; }
                        a[b + i * adim] = top / say;
                    }
                }
            }
        }

        // ---------------------------------------------------------------- her kare

        void LateUpdate()
        {
            if (!HedefHava.Acik) return;
            var cam = Camera.main;
            var mc = MapCamera.I;
            if (cam == null || mc == null) return;
            bool gerek = HedefHava.KarOrtusu > 0.003f || HedefHava.Islaklik > 0.003f || HedefHava.YerYaprak > 0.01f || HedefHava.CicekYaprak > 0.01f || HedefHava.Sicak > 0.01f;
            if (gerek && mesh != null) IzGuncelle(cam, mc);
            Silecekler(mc);
        }

        void IzGuncelle(Camera cam, MapCamera mc)
        {
            // ekranın dört köşesinin yerdeki kutusu
            float x0 = float.MaxValue, y0 = float.MaxValue, x1 = float.MinValue, y1 = float.MinValue;
            var r = cam.pixelRect;
            for (int i = 0; i < 4; i++)
            {
                if (!mc.GroundPoint(cam, new Vector2(i % 2 == 0 ? r.xMin : r.xMax, i < 2 ? r.yMin : r.yMax), out var p)) return;
                x0 = Mathf.Min(x0, p.x); x1 = Mathf.Max(x1, p.x); y0 = Mathf.Min(y0, p.y); y1 = Mathf.Max(y1, p.y);
            }
            // kademeli boy (√2'nin katları) ve ızgaraya oturan köşe: kamera kıpırdadıkça her karede yeniden çizilmesin
            float gor = Mathf.Max(x1 - x0, y1 - y0) + 3f;      // tepe payı
            float boy = Mathf.Clamp(Mathf.Pow(2f, Mathf.Ceil(Mathf.Log(gor * 1.12f, 2f) * 2f) * 0.5f), EnAzBoy, EnCokBoy);
            float iz = boy / 32f;
            var y = new Vector3(Mathf.Round(((x0 + x1 - boy) * 0.5f) / iz) * iz, Mathf.Round(((y0 + y1 - boy) * 0.5f) / iz) * iz, boy);
            int cozunurluk = GrafikKalitesi.Seviye == GrafikKalitesi.Yuksek ? 2048 : GrafikKalitesi.Seviye == GrafikKalitesi.Orta ? 1024 : 512;
            if (rt != null && (rt.width != cozunurluk || !rt.IsCreated()))
            {
                rt.Release();
                Destroy(rt);
                rt = null;
            }
            if (rt == null)
            {
                rt = new RenderTexture(cozunurluk, cozunurluk, 0, RenderTextureFormat.ARGB32, RenderTextureReadWrite.Linear)
                { name = "Hava izleri", wrapMode = TextureWrapMode.Clamp, filterMode = FilterMode.Bilinear, useMipMap = false };
                rt.Create();
                cizili = false;
            }
            if (cizili && y == alan) return;
            alan = y;
            cizili = true;
            cb.Clear();
            cb.SetRenderTarget(rt);
            cb.ClearRenderTarget(false, true, Color.clear);
            cb.SetGlobalVector(IzCizId, new Vector4(y.x, y.y, 1f / boy, boy * M / cozunurluk));
            cb.DrawMesh(mesh, Matrix4x4.identity, mat, 0, 0);
            Graphics.ExecuteCommandBuffer(cb);
            Shader.SetGlobalTexture(IzId, rt);
            Shader.SetGlobalVector(IzYerId, new Vector4(y.x * M, y.y * M, 1f / (boy * M), 1f));
        }

        // ---------------------------------------------------------------- silecekler

        struct OnCam { public bool var; public Vector3 orta, yan, yukari, disari; public float en, boy; }   // aracın yerel uzayı (metre)

        readonly Dictionary<Mesh, OnCam> camlar = new Dictionary<Mesh, OnCam>();
        readonly Matrix4x4[] kollar = new Matrix4x4[96];
        Mesh kolMesh;
        Material kolMat;
        float kolFaz;
        readonly Dictionary<Transform, bool> aracMi = new Dictionary<Transform, bool>();

        void Silecekler(MapCamera mc)
        {
            if (HedefHava.Silecek < 0.08f || mc.Zoom < 0.72f || GrafikKalitesi.Seviye == GrafikKalitesi.Dusuk) return;
            var tr = Traffic.I;
            var cam = Camera.main;
            if (tr == null || tr.Kok == null || cam == null) return;
            if (!mc.GroundPoint(cam, new Vector2(Screen.width * 0.5f, Screen.height * 0.5f), out var odak)) return;
            if (!HedefHava.Duraklat) kolFaz += Mathf.Min(Time.unscaledDeltaTime, 0.1f) * Mathf.Lerp(3.2f, 8.5f, HedefHava.Silecek) * Mathf.Sqrt(HedefHava.Hiz);
            float aci = Mathf.Lerp(-82f, 4f, 0.5f - 0.5f * Mathf.Cos(kolFaz));      // yatık → dik
            float menzil = Mathf.Max(5f, alan.z * 0.7f);
            int n = 0;
            foreach (Transform a in tr.Kok)
            {
                if (n + 2 > kollar.Length) break;
                if (((Vector2)a.position - odak).sqrMagnitude > menzil * menzil || a.childCount == 0 || !a.gameObject.activeInHierarchy) continue;
                if (!aracMi.TryGetValue(a, out bool arac)) { string ad = a.name; aracMi[a] = arac = ad == "Araba" || ad == "Otobüs"; }
                if (!arac) continue;
                var model = a.GetChild(0);
                var mf = model.childCount > 0 ? model.GetChild(0).GetComponent<MeshFilter>() : null;     // LOD0
                if (mf == null || mf.sharedMesh == null) continue;
                if (!camlar.TryGetValue(mf.sharedMesh, out var c)) camlar[mf.sharedMesh] = c = CamBul(mf.sharedMesh);
                if (!c.var) continue;
                var l2w = mf.transform.localToWorldMatrix;
                for (int k = 0; k < 2; k++)
                {
                    var taban = c.orta - c.yukari * (c.boy * 0.47f) + c.yan * (c.en * (k == 0 ? -0.34f : 0.06f)) + c.disari * 0.025f;
                    float uz = Mathf.Min(c.boy * 0.86f, c.en * 0.42f);
                    var don = Quaternion.LookRotation(c.disari, c.yukari) * Quaternion.Euler(0f, 0f, aci);
                    kollar[n++] = l2w * Matrix4x4.TRS(taban, don, new Vector3(1f, uz, 1f));
                }
            }
            if (n == 0) return;
            if (kolMat == null)
            {
                var sh = Shader.Find("KuryeTycoon/HedefToon");
                if (sh == null) return;
                kolMat = new Material(sh) { name = "Silecek", enableInstancing = true };
                kolMat.SetColor("_BaseColor", new Color(0.11f, 0.10f, 0.13f));
                kolMat.SetFloat("_KoseRenk", 0f);
                kolMat.SetFloat("_Tur", 0f);
                kolMesh = new Mesh { name = "Silecek" };
                const float g = 0.022f;
                kolMesh.vertices = new[] { new Vector3(-g, 0f, 0f), new Vector3(g, 0f, 0f), new Vector3(g * 0.7f, 1f, 0f), new Vector3(-g * 0.7f, 1f, 0f) };
                kolMesh.normals = new[] { Vector3.forward, Vector3.forward, Vector3.forward, Vector3.forward };
                kolMesh.triangles = new[] { 0, 1, 2, 0, 2, 3 };
                kolMesh.RecalculateBounds();
            }
            var rp = new RenderParams(kolMat)
            {
                worldBounds = new Bounds(new Vector3(odak.x, odak.y, 0f), Vector3.one * (menzil * 2f + 10f)),
                shadowCastingMode = ShadowCastingMode.Off, receiveShadows = false, layer = gameObject.layer
            };
            Graphics.RenderMeshInstanced(rp, kolMesh, 0, kollar, n);
        }

        /// <summary>Ön cam: modelin öne (−X) bakan cam üçgenleri (tür 6 ya da veride hâlâ düz boyalı duran cam rengi). Şablonda yukarı +Y.</summary>
        static OnCam CamBul(Mesh m)
        {
            var c = new OnCam();
            if (!m.isReadable) return c;
            var v = m.vertices;
            var tur = m.uv2;
            var nrm = m.normals;
            var rk = m.colors32;
            if (tur.Length != v.Length || nrm.Length != v.Length || rk.Length != v.Length) return c;
            var t = m.triangles;
            float top = 0f;
            Vector3 n = Vector3.zero, o = Vector3.zero;
            var uc = new List<int>();
            for (int i = 0; i + 2 < t.Length; i += 3)
            {
                var q = rk[t[i]];
                bool camRengi = Mathf.Abs(q.r - 74) < 8 && Mathf.Abs(q.g - 87) < 8 && Mathf.Abs(q.b - 103) < 8;      // arac.h > AR_CAM
                if (!camRengi && Mathf.RoundToInt(tur[t[i]].x) != 6) continue;
                Vector3 a = v[t[i]], b = v[t[i + 1]], d = v[t[i + 2]];
                var cr = Vector3.Cross(b - a, d - a);
                float al = cr.magnitude;
                if (al < 1e-5f) continue;
                var nn = cr / al;
                if (Vector3.Dot(nn, nrm[t[i]]) < 0f) nn = -nn;
                if (nn.x > -0.30f || Mathf.Abs(nn.z) > 0.6f || (a.y + b.y + d.y) / 3f < 0.7f) continue;
                top += al; n += nn * al; o += (a + b + d) * (al / 3f);
                uc.Add(t[i]); uc.Add(t[i + 1]); uc.Add(t[i + 2]);
            }
            if (top < 0.5f) return c;         // çapraz çarpım: alanın iki katı
            c.disari = n.normalized;
            c.yan = Vector3.Cross(Vector3.up, c.disari).normalized;
            c.yukari = Vector3.Cross(c.disari, c.yan).normalized;
            o /= top;
            float y0 = 0f, y1 = 0f, h0 = 0f, h1 = 0f;
            foreach (int i in uc)
            {
                var e = v[i] - o;
                if (Mathf.Abs(Vector3.Dot(e, c.disari)) > 0.35f) continue;      // başka düzlemdeki cam
                float a = Vector3.Dot(e, c.yan), b = Vector3.Dot(e, c.yukari);
                y0 = Mathf.Min(y0, a); y1 = Mathf.Max(y1, a); h0 = Mathf.Min(h0, b); h1 = Mathf.Max(h1, b);
            }
            c.en = y1 - y0; c.boy = h1 - h0;
            c.orta = o + c.yan * ((y0 + y1) * 0.5f) + c.yukari * ((h0 + h1) * 0.5f);
            c.var = c.en > 0.6f && c.boy > 0.25f;
            return c;
        }
    }
}
