using System.Collections.Generic;
using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>
    /// u240 (deneme): karda tekerlek izi. Yerde kar varken yolda giden kuryelerin arkasında ince bir iz kalır ve yavaşça silinir
    /// (paten izinin şehirdeki karşılığı: hareket yerde görünür). Arabalı kuryede iki iz, diğerlerinde tek iz.
    ///  • Hepsi tek mesh, tek çizim çağrısı: iz parçaları halka tamponda (en çok <see cref="EnCok"/>), mesh saniyede ~8 kez kurulur.
    ///  • Yalnız 3D görünümde ve yakından (karakterler görünürken), yerdeki kar örtüsü yeterliyse (CityMap.KarOrtusu).
    ///  • Ayarlar > Harita > "Karda tekerlek izi (deneme)". Ömür, koyuluk ve renk DioramaAyari'nda (iz*).
    /// </summary>
    public class TekerIzleri : MonoBehaviour
    {
        public static TekerIzleri I { get; private set; }

        const string Anahtar = "KuryeTycoon.TekerIzi";
        static int acikCache = -1;

        public static bool Acik
        {
            get
            {
                if (acikCache < 0) acikCache = PlayerPrefs.GetInt(Anahtar, 1) != 0 ? 1 : 0;
                return acikCache == 1;
            }
            set
            {
                acikCache = value ? 1 : 0;
                PlayerPrefs.SetInt(Anahtar, acikCache);
                PlayerPrefs.Save();
            }
        }

        const int EnCok = 5000;              // iz parçası
        const float AdimBoyu = 0.05f;        // bu kadar gidince yeni parça (dünya birimi; 1 kare = 10 m)
        const float KarEsigi = 0.15f;        // KarOrtusu / 0,5 bunun altındaysa iz bırakılmaz

        struct Parca
        {
            public Vector3 a, b;
            public float en, dogum;
        }

        readonly Parca[] parcalar = new Parca[EnCok];
        int bas, sayi;
        readonly Dictionary<Courier, Vector3> sonIz = new Dictionary<Courier, Vector3>();
        readonly List<Courier> silinecek = new List<Courier>();

        Mesh mesh;
        MeshRenderer mr;
        Material mat;
        float kurmaZamani;
        readonly List<Vector3> kose = new List<Vector3>();
        readonly List<Vector2> uv = new List<Vector2>();
        readonly List<Color32> renk = new List<Color32>();
        readonly List<int> ucgen = new List<int>();
        static readonly int RenkId = Shader.PropertyToID("_Renk");

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Sifirla()
        {
            I = null;
            acikCache = -1;
        }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Boot()
        {
            if (I != null) return;
            var go = new GameObject("Teker izleri");
            DontDestroyOnLoad(go);
            go.AddComponent<TekerIzleri>();
        }

        void Awake()
        {
            I = this;
            var sh = Shader.Find("KuryeTycoon/TekerIzi");
            if (sh == null)
            {
                Debug.LogWarning("Kurye Tycoon: TekerIzi gölgelendiricisi bulunamadı (Resources/Gorsel/TekerIzi.shader); teker izleri kapalı.");
                enabled = false;
                return;
            }
            mat = new Material(sh) { name = "Teker izi" };
            mesh = new Mesh { name = "Teker izleri" };
            mesh.indexFormat = UnityEngine.Rendering.IndexFormat.UInt32;
            mesh.MarkDynamic();
            gameObject.AddComponent<MeshFilter>().sharedMesh = mesh;
            mr = gameObject.AddComponent<MeshRenderer>();
            mr.sharedMaterial = mat;
            mr.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            mr.receiveShadows = false;
            mr.lightProbeUsage = UnityEngine.Rendering.LightProbeUsage.Off;
            mr.reflectionProbeUsage = UnityEngine.Rendering.ReflectionProbeUsage.Off;
            mr.enabled = false;
        }

        void OnDestroy()
        {
            if (I == this) I = null;
            if (mat != null) Destroy(mat);
            if (mesh != null) Destroy(mesh);
        }

        static float KarOrtusu => CityMap.I != null ? Mathf.Clamp01(CityMap.I.KarOrtusu / 0.5f) : 0f;

        void LateUpdate()
        {
            var mc = MapCamera.I;
            bool sahne = Acik && Gorsel3D.Active && mc != null && !mc.FlatMode && GameBootstrap.I != null && GameBootstrap.I.Started;
            float kar = KarOrtusu;
            if (sahne && kar >= KarEsigi) IzBirak();
            else sonIz.Clear();                                   // kar yokken yürünen yol iz bırakmaz; yağınca yeniden başlar

            bool goster = sahne && mc.ShowModels && sayi > 0;
            if (mr.enabled != goster) mr.enabled = goster;
            if (goster && Time.unscaledTime >= kurmaZamani)
            {
                kurmaZamani = Time.unscaledTime + 0.12f;
                MeshKur(kar);
            }
        }

        void IzBirak()
        {
            var cm = CourierManager.I;
            if (cm == null) return;
            foreach (var c in cm.Couriers)
            {
                if (c == null) continue;
                bool yolda = c.State == CourierState.DukkanaGidiyor || c.State == CourierState.MusteriyeGidiyor;
                var model = c.Model;
                if (!yolda || model == null || !model.activeInHierarchy) { sonIz.Remove(c); continue; }
                var p = CityMap.ToWorld(c.Position);
                if (!sonIz.TryGetValue(c, out var son)) { sonIz[c] = p; continue; }
                var d = new Vector2(p.x - son.x, p.y - son.y);
                float L = d.magnitude;
                if (L < AdimBoyu) continue;
                if (L > AdimBoyu * 8f) { sonIz[c] = p; continue; }   // ışınlanma ya da uzun atlama: iz çekme
                if (c.vehicle == VehicleKind.Araba)
                {
                    // iki iz, aracın iki yanında
                    var n = new Vector3(-d.y / L, d.x / L, 0f) * 0.045f;
                    Ekle(son + n, p + n, 0.016f);
                    Ekle(son - n, p - n, 0.016f);
                }
                else Ekle(son, p, c.vehicle == VehicleKind.Motosiklet ? 0.014f : 0.010f);
                sonIz[c] = p;
            }
            if (sonIz.Count > cm.Couriers.Count + 16)
            {
                silinecek.Clear();
                foreach (var k in sonIz.Keys) if (k == null || !cm.Couriers.Contains(k)) silinecek.Add(k);
                foreach (var k in silinecek) sonIz.Remove(k);
            }
        }

        void Ekle(Vector3 a, Vector3 b, float en)
        {
            int i = (bas + sayi) % EnCok;
            if (sayi == EnCok) bas = (bas + 1) % EnCok;
            else sayi++;
            parcalar[i] = new Parca { a = a, b = b, en = en, dogum = Time.time };
        }

        void MeshKur(float kar)
        {
            var ayar = DioramaAyari.Gecerli;
            mat.SetColor(RenkId, ayar.izRengi);
            float omur = Mathf.Max(1f, ayar.izOmru), simdi = Time.time;
            // Ömrü dolanları baştan at
            while (sayi > 0 && simdi - parcalar[bas].dogum > omur) { bas = (bas + 1) % EnCok; sayi--; }
            kose.Clear(); uv.Clear(); renk.Clear(); ucgen.Clear();
            float guc = ayar.izKoyuluk * Mathf.InverseLerp(KarEsigi, 0.6f, kar);
            for (int k = 0; k < sayi; k++)
            {
                ref var p = ref parcalar[(bas + k) % EnCok];
                float yas = (simdi - p.dogum) / omur;
                byte alfa = (byte)Mathf.Clamp(Mathf.RoundToInt(255f * guc * (1f - yas)), 0, 255);
                if (alfa < 3) continue;
                var d = new Vector2(p.b.x - p.a.x, p.b.y - p.a.y);
                float L = d.magnitude;
                if (L < 1e-5f) continue;
                var n = new Vector3(-d.y / L, d.x / L, 0f) * (p.en * 0.5f);
                float za = (CityMap.Organik ? Arazi.Z(p.a.x, p.a.y) : 0f) - 0.003f;   // yukarı −Z
                float zb = (CityMap.Organik ? Arazi.Z(p.b.x, p.b.y) : 0f) - 0.003f;
                var a = new Vector3(p.a.x, p.a.y, za);
                var b = new Vector3(p.b.x, p.b.y, zb);
                int t = kose.Count;
                kose.Add(a - n); kose.Add(a + n); kose.Add(b + n); kose.Add(b - n);
                uv.Add(new Vector2(0f, 0f)); uv.Add(new Vector2(0f, 1f)); uv.Add(new Vector2(1f, 1f)); uv.Add(new Vector2(1f, 0f));
                var r = new Color32(255, 255, 255, alfa);
                renk.Add(r); renk.Add(r); renk.Add(r); renk.Add(r);
                ucgen.Add(t); ucgen.Add(t + 1); ucgen.Add(t + 2);
                ucgen.Add(t); ucgen.Add(t + 2); ucgen.Add(t + 3);
            }
            mesh.Clear();
            mesh.SetVertices(kose);
            mesh.SetUVs(0, uv);
            mesh.SetColors(renk);
            mesh.SetTriangles(ucgen, 0);
            mesh.RecalculateBounds();
        }
    }
}
