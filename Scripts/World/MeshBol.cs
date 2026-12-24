using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace KuryeTycoon
{
    /// <summary>
    /// Bütün şehri kaplayan tek parça yüzeyleri (şehir zemini, kır zemini, yollar) karelere böler. Tek parçayken ekranda bir sokak
    /// görünse de bütün üçgenleri, gölge düşürende her gölge kademesinde yeniden işleniyordu. Köşeler, normaller ve üçgenler aynen
    /// kopyalanır: görüntü değişmez, dikişte ek köşe yoktur.
    /// </summary>
    public static class MeshBol
    {
        const float Boy = 32f;          // kare
        const int EnAz = 6000;          // bundan az üçgenli yüzey bölünmez

        /// <summary>
        /// go'nun tek mesh'ini alt nesnelere böler; çizim ayarları (malzeme, gölge, sıra) aynen geçer, go'nun kendi MeshRenderer'ı kalkar.
        /// uv null olabilir. Küçük yüzeyde ve hedef şehir kapalıyken bir şey yapmaz.
        /// </summary>
        public static void Bol(GameObject go, IList<Vector3> v, IList<Vector3> n, IList<Vector2> uv, IList<int> t)
        {
            if (!HedefSehir.Acik || t.Count < EnAz * 3) return;
            var mf = go.GetComponent<MeshFilter>();
            var mr = go.GetComponent<MeshRenderer>();
            if (mf == null || mr == null) return;
            var dilimler = new Dictionary<Vector2Int, List<int>>();
            for (int i = 0; i + 2 < t.Count; i += 3)
            {
                Vector3 a = v[t[i]], b = v[t[i + 1]], c = v[t[i + 2]];
                var k = new Vector2Int(Mathf.FloorToInt((a.x + b.x + c.x) / 3f / Boy), Mathf.FloorToInt((a.y + b.y + c.y) / 3f / Boy));
                if (!dilimler.TryGetValue(k, out var l)) dilimler[k] = l = new List<int>();
                l.Add(t[i]); l.Add(t[i + 1]); l.Add(t[i + 2]);
            }
            if (dilimler.Count < 2) return;
            var yeniNo = new int[v.Count];
            var yv = new List<Vector3>(); var yn = new List<Vector3>(); var yu = new List<Vector2>();
            foreach (var kv in dilimler)
            {
                yv.Clear(); yn.Clear(); yu.Clear();
                var l = kv.Value;
                for (int i = 0; i < l.Count; i++) yeniNo[l[i]] = -1;
                for (int i = 0; i < l.Count; i++)
                {
                    int e = l[i];
                    if (yeniNo[e] < 0)
                    {
                        yeniNo[e] = yv.Count;
                        yv.Add(v[e]); yn.Add(n[e]);
                        if (uv != null) yu.Add(uv[e]);
                    }
                    l[i] = yeniNo[e];
                }
                var m = new Mesh { name = mf.sharedMesh != null ? mf.sharedMesh.name : go.name };
                if (yv.Count > 65000) m.indexFormat = IndexFormat.UInt32;
                m.SetVertices(yv);
                m.SetNormals(yn);
                if (uv != null) m.SetUVs(0, yu);
                m.SetTriangles(l, 0);
                m.RecalculateBounds();
                var p = new GameObject($"{kv.Key.x},{kv.Key.y}");
                p.transform.SetParent(go.transform, false);
                p.AddComponent<MeshFilter>().sharedMesh = m;
                var r = p.AddComponent<MeshRenderer>();
                r.sharedMaterials = mr.sharedMaterials;
                r.shadowCastingMode = mr.shadowCastingMode;
                r.receiveShadows = mr.receiveShadows;
                r.sortingOrder = mr.sortingOrder;
            }
            var eski = mf.sharedMesh;
            Object.Destroy(mr);
            Object.Destroy(mf);
            if (eski != null) Object.Destroy(eski);
        }
    }
}
