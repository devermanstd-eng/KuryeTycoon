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

        /// <summary>u149: birleşik mesh'in bir köşesi (GPU tamponuyla aynı düzen: konum, normal, renk, uv0, uv1).</summary>
        [System.Runtime.InteropServices.StructLayout(System.Runtime.InteropServices.LayoutKind.Sequential)]
        internal struct Kose
        {
            public Vector3 p, n;
            public Color32 c;
            public Vector4 u0;
            public Vector3 u1;
        }

        static readonly VertexAttributeDescriptor[] KoseDuzeni =
        {
            new VertexAttributeDescriptor(VertexAttribute.Position, VertexAttributeFormat.Float32, 3),
            new VertexAttributeDescriptor(VertexAttribute.Normal, VertexAttributeFormat.Float32, 3),
            new VertexAttributeDescriptor(VertexAttribute.Color, VertexAttributeFormat.UNorm8, 4),
            new VertexAttributeDescriptor(VertexAttribute.TexCoord0, VertexAttributeFormat.Float32, 4),
            new VertexAttributeDescriptor(VertexAttribute.TexCoord1, VertexAttributeFormat.Float32, 3),
        };

        /// <summary>Hesabın sonucu: bir ya da birkaç mesh'in köşe ve indeks dizileri (ilk kn / tn eleman geçerli).</summary>
        public class Sonuc
        {
            // u149: GPU tamponuna doğrudan yazılacak düzende (eskiden beş ayrı liste, ToArray ve RecalculateBounds)
            internal readonly List<(Kose[] v, int kn, int[] t, ushort[] t16, int tn, Bounds b)> parcalar = new List<(Kose[], int, int[], ushort[], int, Bounds)>();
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
            var beyaz = new Color32(255, 255, 255, 255);
            const int Sinir = 300000;
            // u149: diziler baştan yeterli boyda (köşe sayısı indeks sayısını geçmez): büyürken kopyalanmaz. Eskiden donatıların
            // birleştirilmesi yükleme ekranında ~1,9 GB çöp üretiyordu (beş liste, büyüme kopyaları, ToArray).
            int kalanIndeks = 0, enBuyuk = 0;
            foreach (var ucl in h.uc) { kalanIndeks += ucl.Length; enBuyuk = Mathf.Max(enBuyuk, ucl.Length); }
            Kose[] K = null; int[] T = null; int kn = 0, tn = 0;
            Vector3 min = default, max = default;
            void Ac()
            {
                K = new Kose[Mathf.Max(1, Mathf.Min(kalanIndeks, Sinir + enBuyuk))];
                T = new int[Mathf.Max(1, kalanIndeks < (Sinir + enBuyuk) * 4 ? kalanIndeks : (Sinir + enBuyuk) * 4)];
                kn = 0; tn = 0;
                min = new Vector3(float.MaxValue, float.MaxValue, float.MaxValue);
                max = new Vector3(float.MinValue, float.MinValue, float.MinValue);
            }
            Ac();
            // kaynak köşe → birleşik köşe; her hesabın kendi dizileri (hesaplar aynı anda çalışabilir)
            var esleler = new Dictionary<Kaynak, (int[] esle, int[] damga)>();
            int damgaNo = 0;

            void Bitir()
            {
                if (tn == 0) return;
                var b = new Bounds(); b.SetMinMax(min, max);
                ushort[] t16 = null;
                if (kn <= 65000) { t16 = new ushort[tn]; for (int i = 0; i < tn; i++) t16[i] = (ushort)T[i]; }   // küçük indeks (burada, arka planda)
                sonuc.parcalar.Add((K, kn, t16 == null ? T : null, t16, tn, b));
                Ac();
            }

            for (int oi = 0; oi < h.liste.Count; oi++)
            {
                var o = h.liste[oi];
                var k = h.kaynak[oi];
                var uc = h.uc[oi];
                if (kn + uc.Length > Sinir) Bitir();
                if (tn + uc.Length > T.Length) Bitir();   // indeks dizisi doldu (çok tekrar eden köşeli parça)
                kalanIndeks -= uc.Length;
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
                        ed.esle[s] = kn;
                        Vector3 p = M.MultiplyPoint3x4(k.v[s]);
                        min = Vector3.Min(min, p); max = Vector3.Max(max, p);
                        Color32 c = cVar ? k.c[s] : beyaz;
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
                                c.a = 255;
                                u.z = 0f; u.w = 0f; break;
                            case AtolyeKurucu.AnimYok:
                                u.z = 0f; u.w = 0f; break;
                        }
                        K[kn++] = new Kose
                        {
                            p = p,
                            n = nVar ? M.MultiplyVector(k.n[s]).normalized : Vector3.up,
                            c = c,
                            u0 = u,
                            // kalem çizgisi: şeridin öbür ucu da taşınır; yüzeyde uv1 = konum (AtolyeKurucu.MeshYap)
                            u1 = cizgi && u1Var ? M.MultiplyPoint3x4(k.uv1[s]) : p,
                        };
                    }
                    T[tn++] = ed.esle[s];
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
            const MeshUpdateFlags Bayrak = MeshUpdateFlags.DontRecalculateBounds | MeshUpdateFlags.DontValidateIndices | MeshUpdateFlags.DontNotifyMeshUsers;
            foreach (var (v, kn, t, t16, tn, b) in h.parcalar)
            {
                // u149: tek seferde GPU tamponuna (eskiden beş SetXxx(List), SetTriangles ve RecalculateBounds)
                var mesh = new Mesh { name = "Atolye_" + ad };
                mesh.SetVertexBufferParams(kn, KoseDuzeni);
                mesh.SetVertexBufferData(v, 0, 0, kn, 0, Bayrak);
                if (t16 == null)
                {
                    mesh.SetIndexBufferParams(tn, IndexFormat.UInt32);
                    mesh.SetIndexBufferData(t, 0, 0, tn, Bayrak);
                }
                else
                {
                    mesh.SetIndexBufferParams(tn, IndexFormat.UInt16);
                    mesh.SetIndexBufferData(t16, 0, 0, tn, Bayrak);
                }
                mesh.subMeshCount = 1;
                mesh.SetSubMesh(0, new SubMeshDescriptor(0, tn) { bounds = b, firstVertex = 0, vertexCount = kn }, Bayrak);
                mesh.bounds = b;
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
