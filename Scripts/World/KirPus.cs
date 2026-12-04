using UnityEngine;
using UnityEngine.Rendering;

namespace KuryeTycoon
{
    /// <summary>
    /// Kır pusu (u119): şehrin dışındaki kır zemininin üstünde, şehirden uzaklaştıkça koyulaşan hafif saydam pus örtüsü.
    /// Rengi günün saatine uyar (gündüz açık mavi-gri, akşam sıcak mor, gece lacivert; Gorsel3D her karede verir), şehrin
    /// içinde sıfır: şehir net kalır, dış tarlalar ve kenar tepeleri geri çekilir. Düz haritada daha hafif.
    /// Kır zemininin ızgarasında, tepelerin biraz üstünde tek mesh; köşe saydamlığı şehirden uzaklığa göre.
    /// Ayarlar Resources/Gorsel/Atmosfer.asset'te (pusGuc, pusBas, pusTam, pusDuz).
    /// </summary>
    public static class KirPus
    {
        static Material malzeme;
        static GameObject nesne;

        public static void Kur(Transform parent, float x0, float y0, float w, float h)
        {
            var sh = Shader.Find("Universal Render Pipeline/Particles/Unlit");
            if (sh == null) return;
            var ayar = AtmosferAyari.Yukle();
            float bas = ayar != null ? ayar.pusBas : 6f, tam = ayar != null ? ayar.pusTam : 44f;
            if (malzeme == null)
            {
                malzeme = new Material(sh) { name = "KirPus" };
                malzeme.SetFloat("_Surface", 1f);
                malzeme.SetFloat("_Blend", 0f);
                malzeme.SetFloat("_SrcBlend", (float)BlendMode.SrcAlpha);
                malzeme.SetFloat("_DstBlend", (float)BlendMode.OneMinusSrcAlpha);
                malzeme.SetFloat("_ZWrite", 0f);
                malzeme.SetFloat("_Cull", 0f);
                malzeme.EnableKeyword("_SURFACE_TYPE_TRANSPARENT");
                malzeme.renderQueue = (int)RenderQueue.Transparent;
            }
            bool organik = CityMap.Organik;
            int W = CityMap.Width, H = CityMap.Height;
            int nx = Mathf.CeilToInt(w), ny = Mathf.CeilToInt(h);
            var v = new Vector3[(nx + 1) * (ny + 1)];
            var c = new Color[v.Length];
            for (int j = 0; j <= ny; j++)
                for (int i = 0; i <= nx; i++)
                {
                    float x = x0 + w * i / nx, y = y0 + h * j / ny;
                    float dx = Mathf.Max(0f, Mathf.Max(-0.5f - x, x - (W - 0.5f)));
                    float dy = Mathf.Max(0f, Mathf.Max(-0.5f - y, y - (H - 0.5f)));
                    float u = Mathf.Sqrt(dx * dx + dy * dy);
                    float a = Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(bas, tam, u));
                    int q = j * (nx + 1) + i;
                    v[q] = new Vector3(x, y, (organik ? -Arazi.Tepe(x, y) : 0f) - 0.12f);
                    c[q] = new Color(1f, 1f, 1f, a);
                }
            var tr = new int[nx * ny * 6];
            int k = 0;
            for (int j = 0; j < ny; j++)
                for (int i = 0; i < nx; i++)
                {
                    int a = j * (nx + 1) + i, b = a + 1, cc = a + nx + 1, d = cc + 1;
                    tr[k++] = a; tr[k++] = cc; tr[k++] = b;
                    tr[k++] = b; tr[k++] = cc; tr[k++] = d;
                }
            var m = new Mesh { name = "KirPus", indexFormat = IndexFormat.UInt32 };
            m.vertices = v;
            m.colors = c;
            m.triangles = tr;
            m.RecalculateBounds();
            nesne = new GameObject("Kır pusu");
            nesne.transform.SetParent(parent, false);
            nesne.transform.position = new Vector3(0f, 0f, 0.012f);
            nesne.AddComponent<MeshFilter>().sharedMesh = m;
            var mr = nesne.AddComponent<MeshRenderer>();
            mr.sharedMaterial = malzeme;
            mr.shadowCastingMode = ShadowCastingMode.Off;
            mr.receiveShadows = false;
        }

        /// <summary>Her kare (Gorsel3D): pusun rengi günün saatine, gücü görünüme (düz / 3D) göre.</summary>
        public static void Guncelle(Color gok, Color ufuk, float gece)
        {
            if (malzeme == null) return;
            var ayar = AtmosferAyari.Yukle();
            float guc = ayar != null ? ayar.pusGuc : 0.55f, duz = ayar != null ? ayar.pusDuz : 0.45f;
            var cam = MapCamera.I;
            float aci = cam != null ? Mathf.Lerp(duz, 1f, cam.Tilt01) : 1f;
            var renk = Color.Lerp(ufuk, gok, 0.45f);
            renk = Color.Lerp(renk, Color.white, 0.25f * (1f - gece));   // gündüz hafif açık (hava perspektifi)
            renk.a = guc * aci;
            malzeme.SetColor("_BaseColor", renk);
        }
    }
}
