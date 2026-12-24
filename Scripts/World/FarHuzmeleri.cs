using System.Collections.Generic;
using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>
    /// Gece far huzmeleri: hava kararınca yoldaki kuryelerin (bisiklet lambası, scooter, motosiklet, araba) ve trafikteki araba ile
    /// otobüslerin önündeki zemine yumuşak, sıcak bir ışık düşer (Resources/Gorsel/YerIsigi.shader).
    ///  • Gerçek ışık kaynağı değil: zemine yatırılmış toplamalı örgü (<see cref="HuzmeOrgu"/>). Yüzlerce araç için ucuz, Forward'da
    ///    ışık sınırına takılmaz. Bütün huzmeler iki mesh'te toplanır (tam ve yarım güç).
    ///  • u420: örgü yolun yüzeyini izler. Eskiden düz dörtgendi, yüksekliği yalnız aracın ortasındaki araziden alınıyordu: asfaltın
    ///    (araziden ~8,5 cm yukarıda) altında kalıyor, tümsekte ve yokuş başında yola giriyor, üst geçitte aşağıdaki yola düşüyordu.
    ///  • Yalnız 3D görünümde ve yakından (karakterler görünürken), yalnız yolda giden kuryeler (dükkanda / müşteride duran söner).
    ///  • Arabalı kuryenin aracında zaten gerçek far ışığı var (AracAnimasyon): onun huzmesi yarı güçte, iki ışık üst üste parlamasın.
    ///  • Güç ve renk DioramaAyari'nda (farGucu, farRengi).
    /// </summary>
    public class FarHuzmeleri : MonoBehaviour
    {
        public static FarHuzmeleri I { get; private set; }

        class Iz
        {
            public Vector2 son;
            public Vector2 yon = Vector2.right;
            public int arac = -1;          // AracAnimasyon var mı (−1 bakılmadı, 0 yok, 1 var)
        }

        readonly Dictionary<Courier, Iz> izler = new Dictionary<Courier, Iz>();
        readonly List<Courier> silinecek = new List<Courier>();
        Material tam, yarim;
        HuzmeOrgu tamOrgu, yarimOrgu;
        readonly float[] ek = new float[HuzmeOrgu.Satir];
        static readonly int GucId = Shader.PropertyToID("_Guc");
        static readonly int RenkId = Shader.PropertyToID("_Renk");

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Boot()
        {
            if (I != null) return;
            var go = new GameObject("Far huzmeleri");
            DontDestroyOnLoad(go);
            go.AddComponent<FarHuzmeleri>();
        }

        void Awake()
        {
            I = this;
            var sh = Shader.Find("KuryeTycoon/YerIsigi");
            if (sh == null)
            {
                Debug.LogWarning("Kurye Tycoon: YerIsigi gölgelendiricisi bulunamadı (Resources/Gorsel/YerIsigi.shader); far huzmeleri kapalı.");
                enabled = false;
                return;
            }
            tam = new Material(sh) { name = Dil.L("Far huzmesi"), enableInstancing = true };
            yarim = new Material(sh) { name = Dil.L("Far huzmesi (yarım)"), enableInstancing = true };
            tamOrgu = new HuzmeOrgu("Huzme", transform, tam);
            yarimOrgu = new HuzmeOrgu("Huzme (yarım)", transform, yarim);
        }

        void OnDestroy()
        {
            if (I == this) I = null;
            if (tam != null) Destroy(tam);
            if (yarim != null) Destroy(yarim);
            tamOrgu?.Sil(); yarimOrgu?.Sil();
        }

        void LateUpdate()   // u171: ölçüm (SimOlcum)
        {
            long t0 = SimOlcum.Basla();
            LateUpdateOlculen();
            SimOlcum.Bitir(SimOlcum.Bolum.Far, t0);
        }

        void LateUpdateOlculen()
        {
            tamOrgu.Baslat(); yarimOrgu.Baslat();
            var a = DioramaAyari.Gecerli;
            float gece = DayNight.Enabled && GameClock.I != null ? DayNight.Night01 : 0f;
            float guc = Mathf.Max(Mathf.InverseLerp(0.2f, 0.7f, gece), HedefHava.Far * 0.6f) * a.farGucu;     // yağmur, sis ve karda gündüz de
            var mc = MapCamera.I;
            bool goster = guc > 0.01f && Gorsel3D.Active && mc != null && mc.ShowModels && !mc.FlatMode &&
                          GameBootstrap.I != null && GameBootstrap.I.Started;
            if (goster)
            {
                var renk = a.farRengi;
                tam.SetColor(RenkId, renk);
                yarim.SetColor(RenkId, renk);
                tam.SetFloat(GucId, guc);
                yarim.SetFloat(GucId, guc * 0.5f);
                Kuryeler();
                Trafik();
            }
            tamOrgu.Bitir(); yarimOrgu.Bitir();
        }

        void Kuryeler()
        {
            var cm = CourierManager.I;
            if (cm == null) return;
            foreach (var c in cm.Couriers)
            {
                if (c == null) continue;
                if (!izler.TryGetValue(c, out var iz)) { iz = new Iz { son = c.transform.position }; izler[c] = iz; }
                Vector2 yer = c.transform.position;          // u420: çizildiği yer (YolOturt şeride kaydırır); mantık konumu yolun ortası
                var d = yer - iz.son;
                iz.son = yer;
                if (d.sqrMagnitude > 1e-8f) iz.yon = d.normalized;
                var model = c.Model;
                bool yolda = c.State == CourierState.DukkanaGidiyor || c.State == CourierState.MusteriyeGidiyor;
                if (model == null || !model.activeInHierarchy || !yolda) continue;
                if (iz.arac < 0) iz.arac = model.GetComponentInChildren<AracAnimasyon>() != null ? 1 : 0;
                Olcu(c.vehicle, out float boy, out float en, out float on);
                Ciz(yer, iz.yon, boy, en, on, iz.arac == 1);
            }
            // Ayrılan kuryelerin izi silinir
            if (izler.Count > cm.Couriers.Count + 8)
            {
                silinecek.Clear();
                foreach (var k in izler.Keys) if (k == null || !cm.Couriers.Contains(k)) silinecek.Add(k);
                foreach (var k in silinecek) izler.Remove(k);
            }
        }

        static void Olcu(VehicleKind v, out float boy, out float en, out float on)
        {
            switch (v)
            {
                case VehicleKind.Araba: boy = 0.62f; en = 0.30f; on = 0.16f; break;
                case VehicleKind.Motosiklet: boy = 0.44f; en = 0.17f; on = 0.08f; break;
                case VehicleKind.EScooter: boy = 0.28f; en = 0.10f; on = 0.05f; break;
                default: boy = 0.30f; en = 0.11f; on = 0.06f; break;   // bisiklet lambası
            }
        }

        readonly Dictionary<Transform, int> aracTuru = new Dictionary<Transform, int>();

        void Trafik()
        {
            var tr = Traffic.I;
            if (tr == null || !Traffic.Enabled || tr.Kok == null) return;
            if (HedefSehir.Acik && HedefTrafik.Var) { HedefTrafik.Farlar(this); return; }      // u420: üst geçidin yüksekliğini şerit bilir
            foreach (Transform t in tr.Kok)
            {
                if (!t.gameObject.activeInHierarchy) continue;
                if (!aracTuru.TryGetValue(t, out int tur))        // ad her karede okunursa her araç için yazı ayrılır
                {
                    string ad = t.name;
                    aracTuru[t] = tur = ad == "Otobüs" ? 2 : ad == "Araba" ? 1 : 0;
                }
                if (tur == 0) continue;
                bool otobus = tur == 2;
                var ileri = t.TransformDirection(Vector3.right);
                var yon = new Vector2(ileri.x, ileri.y);
                if (yon.sqrMagnitude < 1e-6f) continue;
                Ciz(t.position, yon.normalized, otobus ? 0.8f : 0.62f, otobus ? 0.36f : 0.30f, otobus ? 0.32f : 0.18f, false);
            }
        }

        /// <summary>Aracın önüne (on: aracın merkezinden farlara uzaklık) huzmeyi yerleştirir.</summary>
        void Ciz(Vector2 merkez, Vector2 yon, float boy, float en, float on, bool yarimGuc) =>
            (yarimGuc ? yarimOrgu : tamOrgu).Yolda(merkez + yon * on, yon, Uzat(boy), en, null);

        static float Uzat(float boy) => boy * (1f + 0.35f * HedefHava.Islaklik);     // ıslak yolda ışık uzar

        /// <summary>HedefTrafik'in aracı: far burundan (p) yon yönünde; ekYukseklik(uzaklık): yolun araziden yüksekliği (üst geçit), yoksa null.</summary>
        public void Ekle(Vector2 p, Vector2 yon, float boy, float en, System.Func<float, float> ekYukseklik)
        {
            boy = Uzat(boy);
            if (ekYukseklik == null) { tamOrgu.Yolda(p, yon, boy, en, null); return; }
            for (int i = 0; i < HuzmeOrgu.Satir; i++) ek[i] = ekYukseklik(boy * i / (HuzmeOrgu.Satir - 1));
            tamOrgu.Yolda(p, yon, boy, en, ek);
        }
    }

    /// <summary>
    /// Yere düşen huzmelerin ortak mesh'i (u420): huzme başına <see cref="Satir"/> × <see cref="Sutun"/> köşe, her köşe yolun yüzeyinin
    /// biraz üstünde. FarHuzmeleri (kurye, trafik) ve HedefRay (tren, tramvay) kullanır. Gölgelendirici YerIsigi: uv.x boyuna, uv.y enine.
    /// </summary>
    public class HuzmeOrgu
    {
        public const int Satir = 8, Sutun = 3;
        /// <summary>Yüzeyin üstünde pay (kare): asfalt araziden 8,5–10,5 cm, boya 11 cm, tramvay rayı 13 cm, kaldırım 15 cm yukarıda.</summary>
        const float YolPay = 0.165f / 14f, EskiPay = 0.004f;

        readonly Mesh mesh;
        readonly MeshRenderer cizer;
        readonly List<Vector3> v = new List<Vector3>();
        readonly List<Vector2> uv = new List<Vector2>();
        readonly List<int> t = new List<int>();

        public HuzmeOrgu(string ad, Transform ust, Material m)
        {
            mesh = new Mesh { name = ad };
            mesh.MarkDynamic();
            var go = new GameObject(ad);
            go.transform.SetParent(ust, false);
            go.AddComponent<MeshFilter>().sharedMesh = mesh;
            cizer = go.AddComponent<MeshRenderer>();
            cizer.sharedMaterial = m;
            cizer.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            cizer.receiveShadows = false;
            cizer.lightProbeUsage = UnityEngine.Rendering.LightProbeUsage.Off;
            cizer.reflectionProbeUsage = UnityEngine.Rendering.ReflectionProbeUsage.Off;
            cizer.enabled = false;
        }

        public void Sil() { if (mesh != null) Object.Destroy(mesh); }

        public void Baslat() { v.Clear(); uv.Clear(); t.Clear(); }

        /// <summary>Yola yatan huzme. ek: satır başına araziden yükseklik (kare; üst geçit), yoksa null.</summary>
        public void Yolda(Vector2 p, Vector2 yon, float boy, float en, float[] ek)
        {
            var yan = new Vector2(-yon.y, yon.x) * en;
            float pay = HedefSehir.Acik ? YolPay : EskiPay;
            bool arazi = CityMap.Organik;
            int b = v.Count;
            for (int i = 0; i < Satir; i++)
            {
                float u = i / (float)(Satir - 1);
                var o = p + yon * (boy * u);
                float h = pay + (ek != null ? ek[i] : 0f);
                bool ust = ek != null && ek[i] > 0.02f;          // üst geçitte tabliye yana düz: arazinin yan eğimi alınmaz
                float zo = ust ? Arazi.Z(o.x, o.y) : 0f;
                for (int k = 0; k < Sutun; k++)
                {
                    float w = k / (float)(Sutun - 1);
                    var q = o + yan * (w - 0.5f);
                    v.Add(new Vector3(q.x, q.y, (ust ? zo : arazi ? Arazi.Z(q.x, q.y) : 0f) - h));      // yukarı −Z
                    uv.Add(new Vector2(u, w));
                }
            }
            Ucgenle(b);
        }

        /// <summary>Raya yatan huzme: satır başına yükseklik (dünya z) dışarıdan gelir, yana düzdür.</summary>
        public void Rayda(Vector2 p, Vector2 yon, float boy, float en, float[] z)
        {
            var yan = new Vector2(-yon.y, yon.x) * en;
            int b = v.Count;
            for (int i = 0; i < Satir; i++)
            {
                float u = i / (float)(Satir - 1);
                for (int k = 0; k < Sutun; k++)
                {
                    float w = k / (float)(Sutun - 1);
                    var q = p + yon * (boy * u) + yan * (w - 0.5f);
                    v.Add(new Vector3(q.x, q.y, z[i]));
                    uv.Add(new Vector2(u, w));
                }
            }
            Ucgenle(b);
        }

        void Ucgenle(int b)
        {
            for (int i = 0; i + 1 < Satir; i++)
                for (int k = 0; k + 1 < Sutun; k++)
                {
                    int a = b + i * Sutun + k, c = a + Sutun;
                    t.Add(a); t.Add(a + 1); t.Add(c); t.Add(a + 1); t.Add(c + 1); t.Add(c);
                }
        }

        public void Bitir()
        {
            bool dolu = v.Count > 0;
            if (cizer.enabled != dolu) cizer.enabled = dolu;
            if (!dolu) return;
            mesh.Clear();
            if (v.Count > 65000 && mesh.indexFormat != UnityEngine.Rendering.IndexFormat.UInt32) mesh.indexFormat = UnityEngine.Rendering.IndexFormat.UInt32;
            mesh.SetVertices(v);
            mesh.SetUVs(0, uv);
            mesh.SetTriangles(t, 0, false);
            mesh.bounds = new Bounds(new Vector3(CityMap.Width * 0.5f, CityMap.Height * 0.5f, 0f), new Vector3(400f, 400f, 40f));
        }
    }
}
