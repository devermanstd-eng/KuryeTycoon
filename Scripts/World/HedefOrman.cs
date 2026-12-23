using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace KuryeTycoon
{
    /// <summary>
    /// Hedef şehrin kır ağaçları (u402; <see cref="HedefSehir.KirAgaclari"/>): korular, çit boyu, yol ve nehir kenarı. Binlerce ağaca
    /// nesne kurulmaz: 16 karelik parçalara ayrılır, görünen parçalar Graphics.RenderMeshInstanced ile çizilir. Parça kameraya yakınsa
    /// ayrıntılı, uzaksa en basit model. Süs: kilit, mevsim nesnesi, tıklama yok (mevsim rengi gölgelendiricide).
    /// </summary>
    public class HedefOrman : MonoBehaviour
    {
        const float ParcaBoyu = 16f;     // kare
        const int EnCok = 500;           // tek çizimde kopya sınırı

        class Grup
        {
            public HedefSehir.Sablon sablon;
            public readonly List<Matrix4x4> liste = new List<Matrix4x4>();
            public Matrix4x4[][] parca;
        }

        class Parca
        {
            public Bounds sinir;
            public readonly Dictionary<int, Grup> gruplar = new Dictionary<int, Grup>();
        }

        readonly List<Parca> parcalar = new List<Parca>();
        readonly Plane[] duzlemler = new Plane[6];

        public static void Kur(Transform ust)
        {
            var agaclar = HedefSehir.KirAgaclari;
            if (!HedefSehir.Acik || agaclar == null || agaclar.Length == 0) return;
            var go = new GameObject("Hedef kır ağaçları");
            go.transform.SetParent(ust, false);
            go.AddComponent<HedefOrman>().Hazirla(agaclar);
        }

        void Hazirla(HedefSehir.Agac[] agaclar)
        {
            var dizin = new Dictionary<Vector2Int, Parca>();
            foreach (var a in agaclar)
            {
                var sablonGo = HedefSehir.Al(a.sablon);
                if (sablonGo == null) continue;
                HedefSehir.Doldur(sablonGo);
                var k = new Vector2Int(Mathf.FloorToInt(a.x / ParcaBoyu), Mathf.FloorToInt(a.y / ParcaBoyu));
                var yer = new Vector3(a.x, a.y, 0f);
                if (!dizin.TryGetValue(k, out var p))
                {
                    dizin[k] = p = new Parca { sinir = new Bounds(yer, Vector3.zero) };
                    parcalar.Add(p);
                }
                p.sinir.Encapsulate(yer);
                if (!p.gruplar.TryGetValue(a.sablon, out var g)) p.gruplar[a.sablon] = g = new Grup { sablon = HedefSehir.SablonBilgisi(a.sablon) };
                // şablon metre, yukarı +Y → dünya: 14 m = 1 kare, yukarı −Z
                g.liste.Add(Matrix4x4.TRS(yer, Quaternion.Euler(0f, 0f, a.aci) * Quaternion.Euler(-90f, 0f, 0f), Vector3.one * (a.olcek / 14f)));
            }
            foreach (var p in parcalar)
            {
                p.sinir.Expand(2f);      // taç ve boy payı
                foreach (var g in p.gruplar.Values)
                {
                    int n = (g.liste.Count + EnCok - 1) / EnCok;
                    g.parca = new Matrix4x4[n][];
                    for (int i = 0; i < n; i++) g.parca[i] = g.liste.GetRange(i * EnCok, Mathf.Min(EnCok, g.liste.Count - i * EnCok)).ToArray();
                    g.liste.Clear();
                    g.liste.TrimExcess();
                }
            }
        }

        void LateUpdate()
        {
            var cam = Camera.main;
            if (cam == null || parcalar.Count == 0) return;
            GeometryUtility.CalculateFrustumPlanes(cam, duzlemler);
            var kam = cam.transform.position;
            float tan = 2f * Mathf.Tan(cam.fieldOfView * 0.5f * Mathf.Deg2Rad);
            foreach (var p in parcalar)
            {
                if (!GeometryUtility.TestPlanesAABB(duzlemler, p.sinir)) continue;
                // ağacın (~8 m) ekran boyuna oranı
                float gorus = cam.orthographic ? cam.orthographicSize * 2f : Mathf.Max(0.05f, Mathf.Sqrt(p.sinir.SqrDistance(kam)) * tan);
                float oran = 0.6f / gorus;
                int lod = oran > 0.16f ? 0 : oran > 0.035f ? 1 : 2;
                foreach (var g in p.gruplar.Values)
                {
                    var s = g.sablon;
                    var mesh = lod == 0 ? s.yakin : lod == 1 ? s.orta : s.uzak;
                    var ms = lod == 0 ? s.yakinMat : lod == 1 ? s.ortaMat : s.uzakMat;
                    if (mesh == null) continue;
                    for (int alt = 0; alt < ms.Length && alt < mesh.subMeshCount; alt++)
                    {
                        var rp = new RenderParams(ms[alt])
                        {
                            worldBounds = p.sinir,
                            shadowCastingMode = oran > 0.012f ? ShadowCastingMode.On : ShadowCastingMode.Off,
                            receiveShadows = true,
                            layer = gameObject.layer
                        };
                        foreach (var dizi in g.parca) Graphics.RenderMeshInstanced(rp, mesh, alt, dizi);
                    }
                }
            }
        }
    }
}
