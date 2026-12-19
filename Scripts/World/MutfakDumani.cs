using System.Collections.Generic;
using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>
    /// u318: mutfak buharı. Sıcak yemek yapan (ShopDef.hotFood), açık ve bölgesi açık dükkânların çatısından ara ara küçük
    /// buhar bulutçukları yükselir: doğunca büyür, rüzgârla hafifçe kayar, küçülerek kaybolur. Şehir "çalışıyor" görünsün.
    /// Yalnız görseldir: siparişe, paraya, dengeye ve kayda dokunmaz.
    ///  • Bulutçuk 3B havanın bulut malzemesiyle çizilir (Resources/SehirPaketi/Hava/Hava_bulut_*: aynı ışık ve çizgi dili);
    ///    şekli koddan küçük bir top (ikosfer, 80 üçgen). Bulut modeli yoksa hiç çalışmaz.
    ///  • Yalnız 3B ışık açıkken, düz haritada değilken, yakınlık 0,3'ten büyükken ve kalite Düşük değilken yeni bulutçuk doğar
    ///    (uzaktan zaten seçilmez). Toplu testte (batchmode) kurulmaz.
    /// </summary>
    public class MutfakDumani : MonoBehaviour
    {
        static MutfakDumani I;

        ParticleSystem ps;
        bool denendi;
        float sonrakiAdim, listeZamani;
        readonly List<Shop> mutfaklar = new List<Shop>();
        readonly System.Random r = new System.Random(318);

        const float Adim = 0.25f;          // saniyede dört kez bakılır
        const float Olasilik = 0.32f;      // her adımda bir dükkânın bulutçuk çıkarma olasılığı (dükkân başına ~1,3 / sn)
        const int EnFazla = 700;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Sifirla() { I = null; }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Boot()
        {
            if (I != null || Application.isBatchMode) return;
            var go = new GameObject("Mutfak buharı");
            DontDestroyOnLoad(go);
            I = go.AddComponent<MutfakDumani>();
        }

        void Update()
        {
            if (Time.unscaledTime < sonrakiAdim) return;
            sonrakiAdim = Time.unscaledTime + Adim;
            if (!Calissin()) return;
            if (ps == null && !Kur()) return;

            if (Time.unscaledTime >= listeZamani) ListeYenile();
            if (mutfaklar.Count == 0) return;

            var fx = WeatherFx.I;
            float ruzgar = fx != null && WeatherFx.Enabled ? Mathf.Clamp01(fx.WindAmt) : 0.15f;
            var ep = new ParticleSystem.EmitParams();
            foreach (var s in mutfaklar)
            {
                if (r.NextDouble() > Olasilik) continue;
                Vector3 p = CityMap.ToWorld(s.tile);
                float h = City3D.I != null ? City3D.I.HeightAt(s.tile) : 0f;
                // Çatının üstünde, ortaya yakın rastgele bir nokta (yukarı −Z)
                p.x += Rastgele(-0.18f, 0.18f);
                p.y += Rastgele(-0.18f, 0.18f);
                p.z -= h + 0.05f;
                ep.position = p;
                ep.velocity = new Vector3(0.03f + 0.12f * ruzgar + Rastgele(-0.01f, 0.01f), 0.01f + 0.04f * ruzgar, -Rastgele(0.12f, 0.18f));
                ep.startSize = Rastgele(0.14f, 0.22f);
                ep.startLifetime = Rastgele(2.6f, 3.6f);
                ep.rotation3D = new Vector3(Rastgele(0f, 360f), Rastgele(0f, 360f), Rastgele(0f, 360f));
                ep.startColor = Color.white;
                ps.Emit(ep, 1);
            }
        }

        float Rastgele(float a, float b) => a + (b - a) * (float)r.NextDouble();

        static bool Calissin()
        {
            if (GameBootstrap.I == null || !GameBootstrap.I.Started || CityMap.I == null || City3D.I == null) return false;
            if (!Gorsel3D.Active || Gorsel3D.MenuSahnesi || City3D.AcilisHizli) return false;
            var mc = MapCamera.I;
            if (mc == null || mc.FlatMode || mc.Zoom < 0.3f) return false;
            return GrafikKalitesi.Seviye != GrafikKalitesi.Dusuk;
        }

        /// <summary>Açık, bölgesi açık, sıcak yemek yapan dükkânlar (iki saniyede bir; saat ve bölge değişir).</summary>
        void ListeYenile()
        {
            listeZamani = Time.unscaledTime + 2f;
            mutfaklar.Clear();
            var map = CityMap.I;
            foreach (var s in map.Shops)
            {
                if (s == null || s.def == null || !s.def.hotFood) continue;
                if (!map.IsUnlocked(s.tile) || DukkanSagligi.Kapali(s) || !ShopHours.IsOpen(s.def)) continue;
                mutfaklar.Add(s);
            }
        }

        /// <summary>Parçacık sistemini kurar: 3B havanın bulut malzemesi ve koddan küçük top. Bulut modeli yoksa false (bir kez denenir).</summary>
        bool Kur()
        {
            if (denendi) return false;
            denendi = true;
            // Bulutun malzemelerinden en açığı (bulutun üstü beyaz, altı gri: buhar beyaz olsun)
            Material mat = null;
            float enAcik = -1f;
            foreach (var p in Resources.LoadAll<GameObject>("SehirPaketi/Hava"))
            {
                if (p == null || !p.name.StartsWith("Hava_bulut", System.StringComparison.Ordinal)) continue;
                var rd = p.GetComponentInChildren<Renderer>(true);
                if (rd == null) continue;
                foreach (var m in rd.sharedMaterials)
                {
                    if (m == null) continue;
                    Color c = m.HasProperty("_BaseColor") ? m.GetColor("_BaseColor") : Color.gray;
                    float l = c.r + c.g + c.b;
                    if (l > enAcik) { enAcik = l; mat = m; }
                }
                if (mat != null) break;
            }
            if (mat == null) return false;

            var go = new GameObject("Buhar");
            go.transform.SetParent(transform, false);
            ps = go.AddComponent<ParticleSystem>();
            ps.Stop(true, ParticleSystemStopBehavior.StopEmittingAndClear);
            var main = ps.main;
            main.loop = true;
            main.playOnAwake = false;
            main.simulationSpace = ParticleSystemSimulationSpace.World;
            main.maxParticles = EnFazla;
            main.startSpeed = 0f;
            main.gravityModifier = 0f;
            main.startRotation3D = true;
            var em = ps.emission;
            em.enabled = false;               // yalnız Emit ile
            var shape = ps.shape;
            shape.enabled = false;
            // Doğunca hızla büyür, ortada en büyük, sonra yavaşça küçülüp kaybolur (saydamlık gerekmez)
            var sol = ps.sizeOverLifetime;
            sol.enabled = true;
            var egri = new AnimationCurve(new Keyframe(0f, 0.35f), new Keyframe(0.3f, 1f), new Keyframe(0.75f, 0.85f), new Keyframe(1f, 0f));
            sol.size = new ParticleSystem.MinMaxCurve(1f, egri);
            // Yükselirken yavaşlar (buhar dağılır)
            var lim = ps.limitVelocityOverLifetime;
            lim.enabled = true;
            lim.limit = new ParticleSystem.MinMaxCurve(1f, AnimationCurve.Linear(0f, 0.2f, 1f, 0.06f));
            lim.dampen = 0.08f;
            var rot = ps.rotationOverLifetime;
            rot.enabled = true;
            rot.z = new ParticleSystem.MinMaxCurve(-0.4f, 0.4f);

            var rd2 = go.GetComponent<ParticleSystemRenderer>();
            rd2.renderMode = ParticleSystemRenderMode.Mesh;
            rd2.mesh = Top();
            rd2.alignment = ParticleSystemRenderSpace.World;
            rd2.sharedMaterial = mat;
            rd2.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            rd2.receiveShadows = false;
            rd2.sortingOrder = 17;
            ps.Play();
            return true;
        }

        /// <summary>Yarıçapı 0,5 olan ikosfer (bir kez bölünmüş: 42 köşe, 80 üçgen), dışa bakan normallerle.</summary>
        static Mesh Top()
        {
            float t = (1f + Mathf.Sqrt(5f)) / 2f;
            var v = new List<Vector3>
            {
                new Vector3(-1, t, 0), new Vector3(1, t, 0), new Vector3(-1, -t, 0), new Vector3(1, -t, 0),
                new Vector3(0, -1, t), new Vector3(0, 1, t), new Vector3(0, -1, -t), new Vector3(0, 1, -t),
                new Vector3(t, 0, -1), new Vector3(t, 0, 1), new Vector3(-t, 0, -1), new Vector3(-t, 0, 1),
            };
            int[] f =
            {
                0, 11, 5, 0, 5, 1, 0, 1, 7, 0, 7, 10, 0, 10, 11, 1, 5, 9, 5, 11, 4, 11, 10, 2, 10, 7, 6, 7, 1, 8,
                3, 9, 4, 3, 4, 2, 3, 2, 6, 3, 6, 8, 3, 8, 9, 4, 9, 5, 2, 4, 11, 6, 2, 10, 8, 6, 7, 9, 8, 1,
            };
            var orta = new Dictionary<long, int>();
            int Orta(int a, int b)
            {
                long k = a < b ? ((long)a << 32) | (uint)b : ((long)b << 32) | (uint)a;
                if (orta.TryGetValue(k, out int i)) return i;
                v.Add((v[a] + v[b]) * 0.5f);
                orta[k] = v.Count - 1;
                return v.Count - 1;
            }
            var tri = new List<int>(f.Length * 4);
            for (int i = 0; i < f.Length; i += 3)
            {
                int a = f[i], b = f[i + 1], c = f[i + 2];
                int ab = Orta(a, b), bc = Orta(b, c), ca = Orta(c, a);
                tri.AddRange(new[] { a, ab, ca, b, bc, ab, c, ca, bc, ab, bc, ca });
            }
            var n = new Vector3[v.Count];
            for (int i = 0; i < v.Count; i++) { n[i] = v[i].normalized; v[i] = n[i] * 0.5f; }
            // Üçgenlerin ön yüzü dışa baksın (Unity: Cross(b − a, c − a) ön yüzün normali); ters olanlar çevrilir
            for (int i = 0; i < tri.Count; i += 3)
            {
                Vector3 a = v[tri[i]], b = v[tri[i + 1]], c = v[tri[i + 2]];
                if (Vector3.Dot(Vector3.Cross(b - a, c - a), a + b + c) < 0f) { int x = tri[i + 1]; tri[i + 1] = tri[i + 2]; tri[i + 2] = x; }
            }
            var m = new Mesh { name = "Buhar topu" };
            m.SetVertices(v);
            m.normals = n;
            m.SetTriangles(tri, 0);
            m.RecalculateBounds();
            return m;
        }
    }
}
