using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace KuryeTycoon
{
    /// <summary>
    /// Bina Atölyesi parçalarının çok sayıda kopyasını (sokak donatıları, kıyı sazlıkları) malzeme başına tek mesh'te
    /// birleştirir. Mesh.CombineMeshes yerine kullanılır, çünkü o yalnız konum ve normali taşır:
    ///  • kalem çizgisi şeritlerinin öbür ucu (TEXCOORD1) taşınmıyor, birleşik donatılarda çizgiler yamuluyordu;
    ///  • çevre animasyonunun sabitleri (TEXCOORD0.zw: taban yüksekliği, bayrak çapası, dönme ekseni) taşınmalı.
    /// Birleşik mesh "metre, Y yukarı" uzayında kurulur (atölye model uzayı; CevreAnimasyon.hlsl bu uzayı bekler); onu
    /// taşıyan nesne dünyaya −90° X dönüşü ve ölçekle oturur (dünyada yukarı −Z, kare = 10 m).
    /// </summary>
    public static class AtolyeBirlestirici
    {
        /// <summary>Bir kopya: mesh'in bir alt-mesh'i, üst nesnenin uzayındaki dönüşümüyle. faz: kopyaya özgü rüzgâr fazı (radyan).</summary>
        public struct Ornek
        {
            public Mesh mesh;
            public int sub;
            public Matrix4x4 m;
            public float faz;
        }

        internal class Kaynak
        {
            public Vector3[] v, n;
            public Color32[] c;
            public List<Vector4> uv0 = new List<Vector4>();
            public List<Vector3> uv1 = new List<Vector3>();
            public readonly Dictionary<int, int[]> uc = new Dictionary<int, int[]>();
        }

        static readonly Dictionary<Mesh, Kaynak> kaynaklar = new Dictionary<Mesh, Kaynak>();
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Sifirla() { kaynaklar.Clear(); }

        /// <summary>Birleştirme bitince kaynak dizilerinin kopyalarını bırakır (bellek).</summary>
        public static void Bosalt() { kaynaklar.Clear(); }

        static Kaynak Al(Mesh mesh)
        {
            if (kaynaklar.TryGetValue(mesh, out var k)) return k;
            k = new Kaynak { v = mesh.vertices, n = mesh.normals, c = mesh.colors32 };
            mesh.GetUVs(0, k.uv0);
            mesh.GetUVs(1, k.uv1);
            kaynaklar[mesh] = k;
            return k;
        }

        /// <summary>
        /// u143: birleştirmenin hazırlığı (ana iş parçacığı): kaynak mesh verileri okunur. Sonra <see cref="Hesapla"/> başka iş
        /// parçacığında çalışabilir (Unity API'sine dokunmaz), en son <see cref="Kur(Transform, string, Material, Sonuc, float, bool)"/>
        /// ana iş parçacığında Mesh ve nesneleri kurar.
        /// </summary>
        public class Hazirlik
        {
            internal readonly List<Ornek> liste = new List<Ornek>();
            internal readonly List<Kaynak> kaynak = new List<Kaynak>();
            internal readonly List<int[]> uc = new List<int[]>();
            internal bool cizgi;
            internal Matrix4x4 ters;   // taşıyıcının ters dönüşümü (ana iş parçacığında hesaplanır)
        }

        /// <summary>Hesabın sonucu: bir ya da birkaç mesh'in köşe dizileri.</summary>
        public class Sonuc
        {
            internal readonly List<(Vector3[] v, Vector3[] n, Color32[] c, Vector4[] u0, Vector3[] u1, int[] t)> parcalar =
                new List<(Vector3[], Vector3[], Color32[], Vector4[], Vector3[], int[])>();
        }

        public static Hazirlik Hazirla(Material malzeme, List<Ornek> liste, float olcek)
        {
            // taşıyıcının yerel dönüşümü ve tersi: kopyalar taşıyıcının (metre, Y yukarı) uzayına çevrilir
            var tasiyici = Matrix4x4.TRS(Vector3.zero, Quaternion.Euler(-90f, 0f, 0f), Vector3.one * olcek);
            var h = new Hazirlik { cizgi = malzeme != null && malzeme.name.StartsWith("Pastel_Cizgi"), ters = tasiyici.inverse };
            if (liste == null) return h;
            foreach (var o in liste)
            {
                if (o.mesh == null || !o.mesh.isReadable || o.sub >= o.mesh.subMeshCount) continue;
                var k = Al(o.mesh);
                if (!k.uc.TryGetValue(o.sub, out var uc)) k.uc[o.sub] = uc = o.mesh.GetTriangles(o.sub);
                if (uc.Length == 0) continue;
                h.liste.Add(o); h.kaynak.Add(k); h.uc.Add(uc);
            }
            return h;
        }

        /// <summary>Köşe dizilerini hesaplar. Unity API'si kullanmaz: arka plan iş parçacığında çalışabilir.</summary>
        public static Sonuc Hesapla(Hazirlik h)
        {
            var sonuc = new Sonuc();
            if (h == null || h.liste.Count == 0) return sonuc;
            bool cizgi = h.cizgi;
            var ters = h.ters;

            var V = new List<Vector3>();
            var N = new List<Vector3>();
            var C = new List<Color32>();
            var U0 = new List<Vector4>();
            var U1 = new List<Vector3>();
            var T = new List<int>();
            var beyaz = new Color32(255, 255, 255, 255);
            const int Sinir = 300000;
            // kaynak köşe → birleşik köşe; her hesabın kendi dizileri (hesaplar aynı anda çalışabilir)
            var esleler = new Dictionary<Kaynak, (int[] esle, int[] damga)>();
            int damgaNo = 0;

            void Bitir()
            {
                if (T.Count == 0) return;
                sonuc.parcalar.Add((V.ToArray(), N.ToArray(), C.ToArray(), U0.ToArray(), U1.ToArray(), T.ToArray()));
                V.Clear(); N.Clear(); C.Clear(); U0.Clear(); U1.Clear(); T.Clear();
            }

            for (int oi = 0; oi < h.liste.Count; oi++)
            {
                var o = h.liste[oi];
                var k = h.kaynak[oi];
                var uc = h.uc[oi];
                if (V.Count + uc.Length > Sinir) Bitir();
                if (!esleler.TryGetValue(k, out var ed)) esleler[k] = ed = (new int[k.v.Length], new int[k.v.Length]);
                var M = ters * o.m;
                int damga = ++damgaNo;
                bool nVar = k.n != null && k.n.Length == k.v.Length;
                bool cVar = k.c != null && k.c.Length == k.v.Length;
                bool u0Var = k.uv0.Count == k.v.Length;
                bool u1Var = k.uv1.Count == k.v.Length;
                for (int i = 0; i < uc.Length; i++)
                {
                    int s = uc[i];
                    if (ed.damga[s] != damga)
                    {
                        ed.damga[s] = damga;
                        ed.esle[s] = V.Count;
                        Vector3 p = M.MultiplyPoint3x4(k.v[s]);
                        V.Add(p);
                        N.Add(nVar ? M.MultiplyVector(k.n[s]).normalized : Vector3.up);
                        Color32 c = cVar ? k.c[s] : beyaz;
                        C.Add(c);
                        Vector4 u = u0Var ? k.uv0[s] : Vector4.zero;
                        // animasyon sabitleri kopyanın yerine taşınır (AtolyeKurucu.Topla ile aynı anlam)
                        switch (AtolyeKurucu.AlfadanMod(c.a))
                        {
                            case AtolyeKurucu.AnimSalin: case AtolyeKurucu.AnimHisir: case AtolyeKurucu.AnimSaz:
                                u.z = M.MultiplyPoint3x4(new Vector3(0f, u.z, 0f)).y; u.w += o.faz; break;
                            case AtolyeKurucu.AnimSark:
                                u.z = M.MultiplyPoint3x4(new Vector3(0f, u.z, 0f)).y; break;
                            case AtolyeKurucu.AnimTitrek:
                                u.w += o.faz; break;
                            case AtolyeKurucu.AnimDalga: case AtolyeKurucu.AnimDoner:
                            {
                                Vector3 q = M.MultiplyPoint3x4(new Vector3(u.z, 0f, u.w));
                                u.z = q.x; u.w = q.z; break;
                            }
                            case AtolyeKurucu.AnimKanat:
                                // u101: açılan kanat birleşik mesh'te açılmaz (sabitleri kopyanın yerine taşınmıyor): durağan köşe olur
                                c.a = 255; C[C.Count - 1] = c;
                                u.z = 0f; u.w = 0f; break;
                            case AtolyeKurucu.AnimYok:
                                u.z = 0f; u.w = 0f; break;
                        }
                        U0.Add(u);
                        // kalem çizgisi: şeridin öbür ucu da taşınır; yüzeyde uv1 = konum (AtolyeKurucu.MeshYap)
                        U1.Add(cizgi && u1Var ? M.MultiplyPoint3x4(k.uv1[s]) : p);
                    }
                    T.Add(ed.esle[s]);
                }
            }
            Bitir();
            return sonuc;
        }

        /// <summary>Hesaplanmış köşe dizilerinden Mesh ve nesneleri kurar (ana iş parçacığı).</summary>
        public static List<GameObject> Kur(Transform ust, string ad, Material malzeme, Sonuc h, float olcek, bool golgeDusur)
        {
            var sonuc = new List<GameObject>();
            if (h == null || malzeme == null) return sonuc;
            bool cizgi = malzeme.name.StartsWith("Pastel_Cizgi");
            foreach (var (v, n, c, u0, u1, t) in h.parcalar)
            {
                var mesh = new Mesh { name = "Atolye_" + ad, indexFormat = v.Length > 65000 ? IndexFormat.UInt32 : IndexFormat.UInt16 };
                mesh.SetVertices(v);
                mesh.SetNormals(n);
                mesh.SetColors(c);
                mesh.SetUVs(0, u0);
                mesh.SetUVs(1, u1);
                mesh.SetTriangles(t, 0);
                mesh.RecalculateBounds();
                var go = new GameObject(ad);
                go.transform.SetParent(ust, false);
                go.transform.localRotation = Quaternion.Euler(-90f, 0f, 0f);
                go.transform.localScale = Vector3.one * olcek;
                go.AddComponent<MeshFilter>().sharedMesh = mesh;
                var mr = go.AddComponent<MeshRenderer>();
                mr.sharedMaterial = malzeme;
                mr.shadowCastingMode = golgeDusur && !cizgi ? ShadowCastingMode.On : ShadowCastingMode.Off;
                mr.receiveShadows = true;
                sonuc.Add(go);
            }
            return sonuc;
        }

        /// <summary>
        /// Kopyaları birleştirip <paramref name="ust"/> altında nesne(ler) kurar. Kopya dönüşümleri üst nesnenin uzayında
        /// verilir (dünyada yukarı −Z); olcek: metre → dünya birimi. Çok büyük listeler birkaç mesh'e bölünür.
        /// </summary>
        public static List<GameObject> Kur(Transform ust, string ad, Material malzeme, List<Ornek> liste, float olcek, bool golgeDusur)
        {
            if (liste == null || liste.Count == 0 || malzeme == null) return new List<GameObject>();
            return Kur(ust, ad, malzeme, Hesapla(Hazirla(malzeme, liste, olcek)), olcek, golgeDusur);
        }
    }
}
