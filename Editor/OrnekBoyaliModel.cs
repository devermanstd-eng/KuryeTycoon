using System.Collections.Generic;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace KuryeTycoon.EditorTools
{
    /// <summary>
    /// Kurye Tycoon > Örnek: boyalı sonbahar dioraması. Yeni görsel tarzın (el boyaması, sonbahar, maket bulanıklığı) örneği:
    /// açık sahneye ~8 × 8 m'lik küçük bir köşe kurar: fırça darbeli yaprak kümeli ağaç (KuryeTycoon/BoyaliYaprak), çalılar,
    /// uzun kuru ot öbekleri, boyalı zemin (toprak patika, çimen lekeleri), eski bir ray parçası, sıcak alçak güneş,
    /// mor gölgeler ve tilt-shift bulanıklığı. Main Camera dioramaya çevrilir (Game görünümünde bakılır).
    ///  • Play'e basmadan önce "Örnek: kaldır": örnek sahneye sis ve kendi ışığını koyar (oyun sis kullanmaz).
    ///  • Her şey bellekte kurulur (dosya yazılmaz); sahne kaydedilmezse iz kalmaz. Yeniden çalıştırmak öncekini siler.
    ///  • Model uzayı Unity'nin (Y yukarı, metre); oyundaki şehirden bağımsız bir önizleme.
    /// </summary>
    static class OrnekBoyaliModel
    {
        const string KokAdi = "Örnek · Boyalı sonbahar";

        [MenuItem("Kurye Tycoon/Örnek: boyalı sonbahar dioraması")]
        static void Kur()
        {
            if (EditorApplication.isPlaying) { Debug.LogWarning("Kurye Tycoon · örnek: oyun çalışırken kurulmaz (Play'i durdur)."); return; }
            var eski = GameObject.Find(KokAdi);
            if (eski != null) Object.DestroyImmediate(eski);

            var rng = new System.Random(1127);
            var kok = new GameObject(KokAdi).transform;

            var pastel = Shader.Find("KuryeTycoon/Pastel");
            var yaprakSh = Shader.Find("KuryeTycoon/BoyaliYaprak");
            if (pastel == null || yaprakSh == null) { Debug.LogError("Kurye Tycoon · örnek: gölgelendirici bulunamadı (Pastel / BoyaliYaprak)."); return; }

            Material Boya(Color c, float leke = 0.16f)
            {
                var m = new Material(pastel) { name = "Ornek_Boya" };
                m.SetColor("_BaseColor", c);
                m.SetFloat("_TaramaGuc", 0f);
                m.SetFloat("_IsiktaTarama", 0f);
                m.SetFloat("_KagitGuc", 0.10f);
                m.SetFloat("_LekeGuc", leke);
                m.SetFloat("_LekeOlcek", 1.6f);
                m.SetColor("_GolgeRengi", new Color(0.62f, 0.50f, 0.70f));
                m.SetColor("_IsikRengi", new Color(1.10f, 1.00f, 0.90f));
                return m;
            }

            // tonlar (koyu, parlak, gölge) gölgelendiricide orta tondan çıkar; önizleme yaz (mevsim ağırlıkları boş = taban rengi)
            Shader.SetGlobalVector("_KuryeMevsimW", new Vector4(0f, 1f, 0f, 0f));
            Shader.SetGlobalFloat("_KuryeMevsimKis", 0f);
            Shader.SetGlobalFloat("_KuryeKarOrtu", 0f);
            Shader.SetGlobalFloat("_PastelKis", 0f);
            Material Yaprak(Color orta, bool ot = false)
            {
                var m = new Material(yaprakSh) { name = ot ? "Ornek_Ot" : "Ornek_Yaprak" };
                m.SetColor("_BaseColor", orta);
                m.SetFloat("_Bicim", ot ? 1f : 0f);
                if (ot) { m.SetFloat("_Ruzgar", 0.06f); m.SetFloat("_SapSayisi", 7f); }
                return m;
            }

            var turuncu = Yaprak(new Color(0.93f, 0.50f, 0.13f));
            var altin = Yaprak(new Color(0.90f, 0.68f, 0.20f));
            var yesil = Yaprak(new Color(0.42f, 0.55f, 0.20f));
            var kuruOt = Yaprak(new Color(0.78f, 0.62f, 0.32f), true);
            var yesilOt = Yaprak(new Color(0.40f, 0.52f, 0.18f), true);
            var govde = Boya(new Color(0.30f, 0.20f, 0.16f), 0.10f);
            var zemin = Boya(Color.white, 0.20f);
            var traversM = Boya(new Color(0.36f, 0.24f, 0.18f));
            var rayM = Boya(new Color(0.20f, 0.20f, 0.24f), 0.05f);

            // ---- zemin: köşe renkli, hafif dalgalı; ortadan kıvrılan toprak patika ve ray yatağı
            ZeminKur(kok, zemin, rng);

            // ---- ray: kıvrık eski hat (traversler + iki ray)
            RayKur(kok, traversM, rayM);

            // ---- ağaçlar ve çalılar
            AgacKur(kok, new Vector3(-0.8f, 0f, 0.9f), 2.6f, govde, turuncu, rng, 11);
            AgacKur(kok, new Vector3(2.6f, 0f, 2.4f), 2.0f, govde, altin, rng, 8);
            AgacKur(kok, new Vector3(-5.2f, 0f, -2.6f), 2.8f, govde, altin, rng, 12);
            AgacKur(kok, new Vector3(5.0f, 0f, -3.4f), 2.4f, govde, turuncu, rng, 10);
            AgacKur(kok, new Vector3(-2.4f, 0f, 5.6f), 3.0f, govde, turuncu, rng, 12);
            AgacKur(kok, new Vector3(6.2f, 0f, 4.6f), 2.6f, govde, yesil, rng, 10);
            AgacKur(kok, new Vector3(-7.0f, 0f, 3.4f), 2.2f, govde, turuncu, rng, 9);
            CaliKur(kok, new Vector3(-3.0f, 0f, -1.6f), 0.9f, yesil, rng);
            CaliKur(kok, new Vector3(2.9f, 0f, -2.2f), 0.75f, turuncu, rng);
            CaliKur(kok, new Vector3(0.9f, 0f, 3.2f), 0.7f, yesil, rng);
            CaliKur(kok, new Vector3(-3.2f, 0f, 2.6f), 1.0f, altin, rng);
            CaliKur(kok, new Vector3(4.2f, 0f, 0.2f), 0.8f, altin, rng);
            CaliKur(kok, new Vector3(-1.6f, 0f, -4.4f), 0.9f, turuncu, rng);
            CaliKur(kok, new Vector3(1.8f, 0f, -5.6f), 0.7f, yesil, rng);

            // ---- evler: oyundaki Bina Atölyesi tasarımları (oyundaki boyayla: Pastel, kalem çizgisi yok)
            Shader.SetGlobalFloat("_PastelCizgiGizle", 1f);
            evler.Clear();
            EvKur(kok, "bahceli_ev", new Vector3(4.0f, 0f, 10.5f), 200f);
            EvKur(kok, "kucuk_ev", new Vector3(-3.0f, 0f, 11.0f), 170f);
            EvKur(kok, "fachwerk_ev", new Vector3(10.0f, 0f, 8.0f), 225f);
            EvKur(kok, "dutch_gable", new Vector3(-9.5f, 0f, 8.5f), 145f);

            // ---- otlar: patikadan, raydan ve evlerden uzakta, öbek öbek
            OtlarKur(kok, kuruOt, yesilOt, rng);

            // ---- ışık, ortam, son işlem, kamera
            IsikVeKamera(kok);

            Selection.activeGameObject = kok.gameObject;
            Debug.Log("Kurye Tycoon · örnek: boyalı sonbahar dioraması kuruldu (Game görünümünde bak; Main Camera dioramaya çevrildi).");
        }

        /// <summary>Örneği siler ve sahnenin ışık ayarlarını oyunun beklediği hâle döndürür (oyun sisi kullanmaz).</summary>
        [MenuItem("Kurye Tycoon/Örnek: kaldır")]
        static void Kaldir()
        {
            var eski = GameObject.Find(KokAdi);
            if (eski != null) Object.DestroyImmediate(eski);
            RenderSettings.fog = false;
            var cam = Camera.main;
            if (cam != null) cam.clearFlags = CameraClearFlags.Skybox;
            Debug.Log("Kurye Tycoon · örnek kaldırıldı (sis kapatıldı).");
        }

        // ------------------------------------------------------------------ zemin

        static float Patika(float x, float z) => Mathf.Abs(z - (Mathf.Sin(x * 0.45f) * 1.2f - 0.4f));        // patikaya uzaklık
        static float Ray(float x, float z) => Mathf.Abs(z - (Mathf.Sin(x * 0.30f + 1.1f) * 1.6f + 1.0f));      // ray eksenine uzaklık
        static float RayZ(float x) => Mathf.Sin(x * 0.30f + 1.1f) * 1.6f + 1.0f;

        static void ZeminKur(Transform kok, Material m, System.Random rng)
        {
            const int n = 200; const float boy = 26f;
            var v = new List<Vector3>(); var c = new List<Color>(); var t = new List<int>();
            for (int j = 0; j <= n; j++)
            for (int i = 0; i <= n; i++)
            {
                float x = (i / (float)n - 0.5f) * boy, z = (j / (float)n - 0.5f) * boy;
                float y = (Mathf.PerlinNoise(x * 0.35f + 7f, z * 0.35f) - 0.5f) * 0.25f;
                float pat = Patika(x, z), ray = Ray(x, z);
                y -= Mathf.Clamp01(1f - pat / 0.5f) * 0.05f;
                v.Add(new Vector3(x, y, z));
                // renk: kuru ot sarısı, çimen yeşili lekeleri, toprak patika, ray yatağı (koyu taş-toprak)
                float leke = Mathf.PerlinNoise(x * 0.6f + 3f, z * 0.6f + 9f);
                float ince = Mathf.PerlinNoise(x * 2.7f, z * 2.7f + 4f);
                var kuru = Color.Lerp(new Color(0.56f, 0.50f, 0.28f), new Color(0.72f, 0.62f, 0.34f), ince);
                var cimen = Color.Lerp(new Color(0.26f, 0.40f, 0.16f), new Color(0.44f, 0.56f, 0.22f), ince);
                var renk = Color.Lerp(kuru, cimen, Mathf.SmoothStep(0f, 1f, (leke - 0.40f) * 3f));
                var toprak = Color.Lerp(new Color(0.42f, 0.30f, 0.20f), new Color(0.55f, 0.40f, 0.26f), ince);
                renk = Color.Lerp(renk, toprak, Mathf.SmoothStep(0f, 1f, 1f - (pat - 0.25f) / 0.35f));
                var yatak = Color.Lerp(new Color(0.30f, 0.24f, 0.20f), new Color(0.40f, 0.32f, 0.26f), ince);
                renk = Color.Lerp(renk, yatak, Mathf.SmoothStep(0f, 1f, 1f - (ray - 0.55f) / 0.3f));
                // dökülmüş yapraklar: turuncu benekler
                if (Mathf.PerlinNoise(x * 6f + 11f, z * 6f) > 0.72f) renk = Color.Lerp(renk, new Color(0.88f, 0.48f, 0.14f), 0.6f);
                c.Add(renk);
            }
            for (int j = 0; j < n; j++)
            for (int i = 0; i < n; i++)
            {
                int a = j * (n + 1) + i, b = a + 1, d = a + n + 1, e = d + 1;
                t.Add(a); t.Add(d); t.Add(b); t.Add(b); t.Add(d); t.Add(e);
            }
            var mesh = new Mesh { name = "Ornek_Zemin", indexFormat = IndexFormat.UInt32 };
            mesh.SetVertices(v); mesh.SetColors(c); mesh.SetTriangles(t, 0);
            mesh.RecalculateNormals(); mesh.RecalculateBounds();
            Parca(kok, "Zemin", mesh, m, ShadowCastingMode.Off);
        }

        // ------------------------------------------------------------------ ray

        static void RayKur(Transform kok, Material travers, Material ray)
        {
            var mb = new MeshYapici();
            for (float x = -13f; x <= 13f; x += 0.42f)
            {
                float z = RayZ(x), egim = Mathf.Atan((RayZ(x + 0.05f) - z) / 0.05f) * Mathf.Rad2Deg;
                var q = Quaternion.Euler(0f, -egim, 0f);
                mb.Kutu(new Vector3(x, 0.03f, z), q, new Vector3(0.22f, 0.07f, 1.5f));
            }
            Parca(kok, "Traversler", mb.Mesh("Ornek_Travers"), travers, ShadowCastingMode.On);
            var rb = new MeshYapici();
            foreach (float yan in new[] { -0.5f, 0.5f })
                for (float x = -13f; x < 13f; x += 0.2f)
                {
                    float z0 = RayZ(x), z1 = RayZ(x + 0.2f);
                    var a = new Vector3(x, 0.1f, z0); var b = new Vector3(x + 0.2f, 0.1f, z1);
                    var dik = Vector3.Cross(Vector3.up, (b - a).normalized);
                    a += dik * yan; b += dik * yan;
                    var q = Quaternion.LookRotation(b - a, Vector3.up);
                    rb.Kutu((a + b) * 0.5f, q, new Vector3(0.06f, 0.07f, (b - a).magnitude + 0.01f));
                }
            Parca(kok, "Raylar", rb.Mesh("Ornek_Ray"), ray, ShadowCastingMode.On);
        }

        // ------------------------------------------------------------------ ağaç

        static void AgacKur(Transform kok, Vector3 taban, float boy, Material govdeM, Material yaprakM, System.Random rng, int kumeSayisi)
        {
            var g = new MeshYapici();
            var uclar = new List<Vector3>();
            // gövde: hafif kıvrık, üç parça
            Vector3 p = taban, yon = Vector3.up;
            float r = boy * 0.055f;
            for (int i = 0; i < 3; i++)
            {
                var yeniYon = (yon + new Vector3(R(rng) * 0.25f, 0f, R(rng) * 0.25f)).normalized;
                var q = p + yeniYon * (boy * 0.25f);
                g.Silindir(p, q, r, r * 0.8f);
                if (i >= 1)
                {
                    // dallar
                    int dal = 2;
                    for (int k = 0; k < dal; k++)
                    {
                        float aci = (float)rng.NextDouble() * Mathf.PI * 2f;
                        var dy = new Vector3(Mathf.Cos(aci), 0.75f + (float)rng.NextDouble() * 0.4f, Mathf.Sin(aci)).normalized;
                        var uc = q + dy * boy * (0.28f + (float)rng.NextDouble() * 0.12f);
                        g.Silindir(q, uc, r * 0.45f, r * 0.2f);
                        uclar.Add(uc);
                    }
                }
                p = q; yon = yeniYon; r *= 0.8f;
            }
            uclar.Add(p + Vector3.up * boy * 0.12f);
            Parca(kok, "Gövde", g.Mesh("Ornek_Govde"), govdeM, ShadowCastingMode.On);

            // taç: dal uçlarında ve aralarında küre kümeler
            var tac = new KartYapici();
            float kumeR = boy * 0.30f;
            var merkezler = new List<Vector3>(uclar);
            while (merkezler.Count < kumeSayisi)
            {
                var a = uclar[rng.Next(uclar.Count)]; var b = uclar[rng.Next(uclar.Count)];
                merkezler.Add(Vector3.Lerp(a, b, 0.5f) + new Vector3(R(rng), R(rng) * 0.5f + 0.1f, R(rng)) * kumeR * 0.6f);
            }
            foreach (var m in merkezler)
            {
                float kr = kumeR * (0.75f + (float)rng.NextDouble() * 0.45f);
                tac.Kume(m, kr, 120, kr * 0.40f, rng);
            }
            Parca(kok, "Taç", tac.Mesh("Ornek_Tac"), yaprakM, ShadowCastingMode.On);
        }

        static void CaliKur(Transform kok, Vector3 taban, float boy, Material m, System.Random rng)
        {
            var k = new KartYapici();
            for (int i = 0; i < 3; i++)
            {
                var merkez = taban + new Vector3(R(rng) * boy * 0.5f, boy * (0.45f + 0.15f * i), R(rng) * boy * 0.5f);
                k.Kume(merkez, boy * 0.55f, 70, boy * 0.30f, rng);
            }
            Parca(kok, "Çalı", k.Mesh("Ornek_Cali"), m, ShadowCastingMode.On);
        }

        // ------------------------------------------------------------------ evler

        static readonly List<Vector3> evler = new List<Vector3>();

        /// <summary>Bina Atölyesi tasarımını (Resources/Atolye/Tasarimlar) oyundaki gibi kurar; önü kameraya döner.</summary>
        static void EvKur(Transform kok, string ad, Vector3 yer, float aci)
        {
            if (AtolyeKurucu.Kut == null) { Debug.LogWarning("Kurye Tycoon · örnek: parça kütüphanesi okunamadı"); return; }
            var json = AtolyeUretici.TasarimJson(ad);
            var t = AtolyeKurucu.TasarimOku(json);
            if (t == null) { Debug.LogWarning("Kurye Tycoon · örnek: tasarım yok: " + ad); return; }
            var go = new GameObject("Ev · " + ad);
            go.transform.SetParent(kok, false);
            try { AtolyeUretici.Doldur(go, t, false); }
            catch (System.Exception ex) { Debug.LogError("Kurye Tycoon · örnek: " + ad + " kurulamadı: " + ex); }
            Object.DestroyImmediate(t);
            go.transform.localPosition = yer;
            go.transform.localRotation = Quaternion.Euler(0f, aci, 0f);
            go.transform.localScale = Vector3.one * 0.45f; // diorama ölçeği: ağaçlar 3–4 m, evler oyunda ~10 m
            foreach (var r in go.GetComponentsInChildren<Renderer>()) { r.shadowCastingMode = ShadowCastingMode.On; r.receiveShadows = true; }
            evler.Add(yer);
        }

        static bool EveYakin(float x, float z)
        {
            foreach (var e in evler) if ((new Vector2(x, z) - new Vector2(e.x, e.z)).sqrMagnitude < 3.2f * 3.2f) return true;
            return false;
        }

        // ------------------------------------------------------------------ ot

        static void OtlarKur(Transform kok, Material kuru, Material yesil, System.Random rng)
        {
            var ky = new KartYapici(); var yy = new KartYapici();
            int konan = 0;
            for (int deneme = 0; deneme < 20000 && konan < 2200; deneme++)
            {
                float x = ((float)rng.NextDouble() - 0.5f) * 18f, z = ((float)rng.NextDouble() - 0.5f) * 18f;
                if (Patika(x, z) < 0.45f || Ray(x, z) < 0.95f || EveYakin(x, z)) continue;
                // öbekler: gürültünün yüksek olduğu yerlerde sık
                float yogun = Mathf.PerlinNoise(x * 0.7f + 21f, z * 0.7f + 5f);
                if ((float)rng.NextDouble() > yogun * 1.4f - 0.2f) continue;
                float y = (Mathf.PerlinNoise(x * 0.35f + 7f, z * 0.35f) - 0.5f) * 0.25f;
                bool yesilMi = Mathf.PerlinNoise(x * 0.6f + 3f, z * 0.6f + 9f) > 0.48f;
                float boy = 0.35f + (float)rng.NextDouble() * 0.55f * yogun + (yesilMi ? 0f : 0.15f);
                (yesilMi ? yy : ky).Obek(new Vector3(x, y - 0.02f, z), boy, boy * 0.9f, rng);
                konan++;
            }
            Parca(kok, "Kuru ot", ky.Mesh("Ornek_KuruOt"), kuru, ShadowCastingMode.On);
            Parca(kok, "Yeşil ot", yy.Mesh("Ornek_YesilOt"), yesil, ShadowCastingMode.On);
        }

        // ------------------------------------------------------------------ ışık, son işlem, kamera

        static void IsikVeKamera(Transform kok)
        {
            // alçak, sıcak sonbahar güneşi
            var gGo = new GameObject("Güneş (örnek)");
            gGo.transform.SetParent(kok, false);
            gGo.transform.rotation = Quaternion.Euler(32f, -48f, 0f);
            var gunes = gGo.AddComponent<Light>();
            gunes.type = LightType.Directional;
            gunes.color = new Color(1.00f, 0.86f, 0.68f);
            gunes.intensity = 1.25f;
            gunes.shadows = LightShadows.Soft;
            gunes.shadowStrength = 0.85f;
            RenderSettings.sun = gunes;
#if UNITY_6000_4_OR_NEWER
            var isiklar = Object.FindObjectsByType<Light>();
#else
            var isiklar = Object.FindObjectsByType<Light>(FindObjectsSortMode.None);
#endif
            foreach (var l in isiklar)
                if (l != gunes && l.type == LightType.Directional) l.enabled = false;

            // ortam: gökyüzü mor-mavi, ufuk sıcak, yer kahve
            RenderSettings.ambientMode = AmbientMode.Trilight;
            RenderSettings.ambientSkyColor = new Color(0.46f, 0.48f, 0.66f);
            RenderSettings.ambientEquatorColor = new Color(0.62f, 0.48f, 0.40f);
            RenderSettings.ambientGroundColor = new Color(0.30f, 0.22f, 0.18f);
            RenderSettings.fog = true;
            RenderSettings.fogMode = FogMode.Linear;
            RenderSettings.fogColor = new Color(0.66f, 0.60f, 0.58f);
            RenderSettings.fogStartDistance = 15f;
            RenderSettings.fogEndDistance = 45f;
            DynamicGI.UpdateEnvironment();

            // son işlem: sıcak ışık / mor gölge, doygunluk, ışıma, tilt-shift
            var vGo = new GameObject("Son işlem (örnek)");
            vGo.transform.SetParent(kok, false);
            var vol = vGo.AddComponent<Volume>();
            vol.isGlobal = true;
            vol.priority = 50f;
            var prof = ScriptableObject.CreateInstance<VolumeProfile>();
            prof.name = "Ornek_SonIslem";
            var ton = prof.Add<Tonemapping>(true); ton.mode.Override(TonemappingMode.Neutral);
            var renk = prof.Add<ColorAdjustments>(true);
            renk.saturation.Override(10f); renk.contrast.Override(10f); renk.postExposure.Override(0.1f);
            renk.colorFilter.Override(Color.white);
            var bol = prof.Add<SplitToning>(true);
            bol.shadows.Override(new Color(0.40f, 0.34f, 0.62f)); bol.highlights.Override(new Color(1.0f, 0.82f, 0.62f)); bol.balance.Override(-25f);
            var isima = prof.Add<Bloom>(true);
            isima.intensity.Override(0.45f); isima.threshold.Override(0.85f); isima.scatter.Override(0.75f);
            isima.tint.Override(new Color(1f, 0.85f, 0.70f));
            var kenar = prof.Add<Vignette>(true); kenar.intensity.Override(0.22f); kenar.smoothness.Override(0.6f);
            var dof = prof.Add<DepthOfField>(true);
            // maket bulanıklığı: odaktan uzaklaşan arka plan yumuşar (Bokeh bu ölçekte her yeri bulanıklaştırıyordu)
            dof.mode.Override(DepthOfFieldMode.Gaussian);
            dof.gaussianStart.Override(16f); dof.gaussianEnd.Override(28f); dof.gaussianMaxRadius.Override(1.2f);
            dof.highQualitySampling.Override(true);
            vol.sharedProfile = prof;

            // kamera: yukarıdan ~40° eğik, dar açı (maket gibi)
            var cam = Camera.main;
            if (cam == null)
            {
                var cGo = new GameObject("Main Camera") { tag = "MainCamera" };
                cam = cGo.AddComponent<Camera>();
            }
            cam.transform.position = new Vector3(-6.5f, 9.0f, -7.0f);
            cam.transform.LookAt(new Vector3(1.0f, 0.5f, 3.0f));
            cam.fieldOfView = 38f;
            cam.nearClipPlane = 0.1f;
            cam.farClipPlane = 100f;
            cam.clearFlags = CameraClearFlags.SolidColor;
            cam.backgroundColor = new Color(0.66f, 0.60f, 0.58f);
            var ek = cam.GetUniversalAdditionalCameraData();
            ek.renderPostProcessing = true;
            ek.antialiasing = AntialiasingMode.SubpixelMorphologicalAntiAliasing;
            ek.renderShadows = true;

            var sv = SceneView.lastActiveSceneView;
            if (sv != null) { sv.AlignViewToObject(cam.transform); sv.Repaint(); }
        }

        // ------------------------------------------------------------------ yardımcılar

        static float R(System.Random r) => (float)r.NextDouble() * 2f - 1f;

        static void Parca(Transform kok, string ad, Mesh mesh, Material m, ShadowCastingMode golge)
        {
            var go = new GameObject(ad);
            go.transform.SetParent(kok, false);
            go.AddComponent<MeshFilter>().sharedMesh = mesh;
            var mr = go.AddComponent<MeshRenderer>();
            mr.sharedMaterial = m;
            mr.shadowCastingMode = golge;
            mr.receiveShadows = true;
        }

        /// <summary>Düz yüzlü kutu ve silindir mesh.i (gövde, ray, travers).</summary>
        class MeshYapici
        {
            readonly List<Vector3> v = new List<Vector3>(); readonly List<int> t = new List<int>();

            public void Kutu(Vector3 o, Quaternion q, Vector3 boyut)
            {
                var h = boyut * 0.5f;
                Vector3 K(float x, float y, float z) => o + q * new Vector3(x * h.x, y * h.y, z * h.z);
                Yuz(K(-1, 1, -1), K(-1, 1, 1), K(1, 1, 1), K(1, 1, -1));
                Yuz(K(-1, -1, -1), K(1, -1, -1), K(1, -1, 1), K(-1, -1, 1));
                Yuz(K(-1, -1, 1), K(1, -1, 1), K(1, 1, 1), K(-1, 1, 1));
                Yuz(K(1, -1, -1), K(-1, -1, -1), K(-1, 1, -1), K(1, 1, -1));
                Yuz(K(1, -1, 1), K(1, -1, -1), K(1, 1, -1), K(1, 1, 1));
                Yuz(K(-1, -1, -1), K(-1, -1, 1), K(-1, 1, 1), K(-1, 1, -1));
            }

            public void Silindir(Vector3 a, Vector3 b, float ra, float rb, int kenar = 8)
            {
                var ekse = (b - a).normalized;
                var x = Vector3.Cross(ekse, Mathf.Abs(ekse.y) > 0.9f ? Vector3.right : Vector3.up).normalized;
                var z = Vector3.Cross(ekse, x);
                for (int i = 0; i < kenar; i++)
                {
                    float a0 = i * Mathf.PI * 2f / kenar, a1 = (i + 1) * Mathf.PI * 2f / kenar;
                    var d0 = x * Mathf.Cos(a0) + z * Mathf.Sin(a0); var d1 = x * Mathf.Cos(a1) + z * Mathf.Sin(a1);
                    Yuz(a + d0 * ra, a + d1 * ra, b + d1 * rb, b + d0 * rb);
                }
            }

            void Yuz(Vector3 a, Vector3 b, Vector3 c, Vector3 d)
            {
                int k = v.Count;
                v.Add(a); v.Add(b); v.Add(c); v.Add(d);
                t.Add(k); t.Add(k + 2); t.Add(k + 1); t.Add(k); t.Add(k + 3); t.Add(k + 2);
            }

            public Mesh Mesh(string ad)
            {
                var m = new Mesh { name = ad, indexFormat = IndexFormat.UInt32 };
                m.SetVertices(v); m.SetTriangles(t, 0);
                var c = new Color[v.Count]; for (int i = 0; i < c.Length; i++) c[i] = Color.white;
                m.colors = c;
                m.RecalculateNormals(); m.RecalculateBounds();
                return m;
            }
        }

        /// <summary>Yaprak ve ot kartları (KuryeTycoon/BoyaliYaprak köşe verisiyle).</summary>
        class KartYapici
        {
            readonly List<Vector3> v = new List<Vector3>(), n = new List<Vector3>();
            readonly List<Vector4> uv = new List<Vector4>();      // xy kart uv'si, z küme yarıçapı (ot: boy)
            readonly List<Vector3> kume = new List<Vector3>();    // küme merkezi
            readonly List<Color> c = new List<Color>();
            readonly List<int> t = new List<int>();

            void Kart(Vector3 o, Vector3 sag, Vector3 ust, Vector3 normal, Vector4 k, Color renk)
            {
                int i = v.Count;
                v.Add(o - sag - ust); v.Add(o + sag - ust); v.Add(o + sag + ust); v.Add(o - sag + ust);
                uv.Add(new Vector4(0, 0, k.w, 0)); uv.Add(new Vector4(1, 0, k.w, 0)); uv.Add(new Vector4(1, 1, k.w, 0)); uv.Add(new Vector4(0, 1, k.w, 0));
                renk = new Color(renk.r * 0.85f, renk.g * 0.85f, renk.b * 0.85f, renk.a);
                for (int j = 0; j < 4; j++) { n.Add(normal); kume.Add(k); c.Add(renk); }
                t.Add(i); t.Add(i + 1); t.Add(i + 2); t.Add(i); t.Add(i + 2); t.Add(i + 3);
            }

            /// <summary>Küre biçimli yaprak kümesi: kartlar daha çok yüzeye yakın, dışa bakar.</summary>
            public void Kume(Vector3 merkez, float yaricap, int adet, float kartBoyu, System.Random rng)
            {
                var k = new Vector4(merkez.x, merkez.y, merkez.z, yaricap);
                for (int i = 0; i < adet; i++)
                {
                    var d = Random3(rng);
                    if (d.y < -0.4f) d.y *= 0.5f;                     // alt yüz basık
                    float uz = Mathf.Lerp(0.35f, 1f, Mathf.Sqrt((float)rng.NextDouble())) * yaricap;
                    var o = merkez + d.normalized * uz;
                    var normal = (d.normalized + Random3(rng) * 0.6f).normalized;
                    var sag = Vector3.Cross(normal, Random3(rng)).normalized;
                    var ust = Vector3.Cross(normal, sag).normalized;
                    float s = kartBoyu * (0.7f + (float)rng.NextDouble() * 0.6f) * 0.5f;
                    float ton = 0.85f + (float)rng.NextDouble() * 0.3f;
                    var renk = new Color(ton * (0.95f + (float)rng.NextDouble() * 0.1f), ton, ton * (0.9f + (float)rng.NextDouble() * 0.1f), (float)rng.NextDouble());
                    // birkaç yaprak henüz dönmemiş (yeşilimsi) ya da kurumuş (kahve): taç tek renk olmasın
                    double sans = rng.NextDouble();
                    if (sans < 0.10) renk = new Color(renk.r * 0.62f, renk.g * 0.95f, renk.b * 0.55f, renk.a);
                    else if (sans < 0.18) renk = new Color(renk.r * 0.72f, renk.g * 0.62f, renk.b * 0.6f, renk.a);
                    Kart(o, sag * s, ust * s, normal, k, renk);
                }
            }

            /// <summary>Ot öbeği: tabandan dikilen üç çapraz kart.</summary>
            public void Obek(Vector3 taban, float boy, float genislik, System.Random rng)
            {
                var k = new Vector4(taban.x, taban.y, taban.z, boy);
                float aci0 = (float)rng.NextDouble() * 180f;
                for (int i = 0; i < 3; i++)
                {
                    var yon = Quaternion.Euler(0f, aci0 + i * 60f, 0f) * Vector3.right;
                    var egim = new Vector3(R(rng), 0f, R(rng)) * 0.15f;
                    var ust = (Vector3.up + egim).normalized * boy * 0.5f;
                    var sag = yon * genislik * 0.5f;
                    float ton = 0.85f + (float)rng.NextDouble() * 0.3f;
                    var renk = new Color(ton, ton * (0.95f + (float)rng.NextDouble() * 0.1f), ton * 0.95f, (float)rng.NextDouble());
                    Kart(taban + ust, sag, ust, Vector3.Cross(sag, ust).normalized, k, renk);
                }
            }

            static Vector3 Random3(System.Random r)
            {
                Vector3 p;
                do p = new Vector3(R(r), R(r), R(r)); while (p.sqrMagnitude > 1f || p.sqrMagnitude < 1e-4f);
                return p;
            }

            public Mesh Mesh(string ad)
            {
                var m = new Mesh { name = ad, indexFormat = IndexFormat.UInt32 };
                m.SetVertices(v); m.SetNormals(n); m.SetUVs(0, uv); m.SetUVs(1, kume); m.SetColors(c);
                m.SetTriangles(t, 0);
                m.RecalculateBounds();
                return m;
            }
        }
    }
}
