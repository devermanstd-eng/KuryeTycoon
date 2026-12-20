using System.IO;
using UnityEditor;
using UnityEngine;

namespace KuryeTycoon.EditorTools
{
    /// <summary>
    /// u233: oyun açıkken (Play) stilize kuryeyi şirket renkleri ve marka dokularıyla (arma + ad: çanta arkası, yanları, göğüs)
    /// dört yönden yakın çeker ve proje kökündeki KuryeOnizleme/kurye_marka.png'ye yazar. Haritada kurye birkaç piksel
    /// olduğu için marka levhalarını denetlemenin yolu bu. Sahneye bir şey bırakmaz (geçici nesneler çekimden sonra silinir).
    /// </summary>
    public static class KuryeMarkaOnizleme
    {
        const int Kare = 512, Katman = 31;
        static GameObject kok;
        static Camera kam;
        static Light isik;
        static RenderTexture rt;
        static int bekle, yon;
        static Texture2D tuval;
        static Bounds sinir;

        [MenuItem("Kurye Tycoon/Deneme: Kurye marka yakın çekimi (oyun açıkken)")]
        static void Baslat()
        {
            if (!Application.isPlaying) { EditorUtility.DisplayDialog("Kurye marka", "Önce oyunu başlat (Play), bir şirket kur ya da yükle.", "Tamam"); return; }
            var prefab = Resources.Load<GameObject>(CharacterVisuals.StilizeFolder + "/Kurye");
            if (prefab == null) { Debug.LogError("Kurye Tycoon: Resources/Stilize/Kurye yok"); return; }
            Temizle();
            kok = Object.Instantiate(prefab, new Vector3(0f, -4000f, 0f), Quaternion.identity);
            kok.name = "KuryeMarkaOnizleme";
            foreach (var a in kok.GetComponentsInChildren<Animator>()) a.enabled = false;
            foreach (var t in kok.GetComponentsInChildren<Transform>(true)) t.gameObject.layer = Katman;
            var rs = kok.GetComponentsInChildren<Renderer>();
            sinir = new Bounds(kok.transform.position, Vector3.zero);
            bool ilk = true;
            foreach (var r in rs)
            {
                CharacterVisuals.TintCompanyColors(r);
                if (ilk) { sinir = r.bounds; ilk = false; } else sinir.Encapsulate(r.bounds);
            }
            var ko = new GameObject("KuryeMarkaOnizleme_Kamera");
            kam = ko.AddComponent<Camera>();
            kam.cullingMask = 1 << Katman;
            kam.clearFlags = CameraClearFlags.SolidColor;
            kam.backgroundColor = new Color(0.16f, 0.15f, 0.14f, 1f);
            kam.fieldOfView = 30f;
            kam.nearClipPlane = 0.01f;
            kam.farClipPlane = 100f;
            rt = new RenderTexture(Kare, Kare, 24, RenderTextureFormat.ARGB32) { antiAliasing = 4 };
            kam.targetTexture = rt;
            var lo = new GameObject("KuryeMarkaOnizleme_Isik");
            isik = lo.AddComponent<Light>();
            isik.type = LightType.Directional;
            isik.intensity = 1.3f;
            isik.cullingMask = 1 << Katman;
            tuval = new Texture2D(Kare * 4, Kare, TextureFormat.RGB24, false);
            yon = 0;
            bekle = 8;   // marka dokuları birkaç karede çizilir
            Yerles();
            EditorApplication.update -= Guncelle;
            EditorApplication.update += Guncelle;
        }

        /// <summary>Kamerayı sıradaki yöne koyar: dört yatay yön, biraz yukarıdan.</summary>
        static void Yerles()
        {
            float boy = Mathf.Max(sinir.size.x, sinir.size.y, sinir.size.z);
            float aci = yon * 90f;
            // modelin "yukarı" ekseni: en uzun boyut (FBX içe aktarımına göre Y ya da Z)
            Vector3 yukari = sinir.size.y >= sinir.size.z ? Vector3.up : Vector3.forward;
            Vector3 yatay1 = yukari == Vector3.up ? Vector3.forward : Vector3.up;
            Vector3 dir = Quaternion.AngleAxis(aci, yukari) * yatay1;
            Vector3 hedef = sinir.center + yukari * (boy * 0.12f);
            kam.transform.position = hedef + dir * boy * 2.3f + yukari * boy * 0.35f;
            kam.transform.LookAt(hedef, yukari);
            isik.transform.rotation = Quaternion.LookRotation(-(dir + yukari * 0.6f + Vector3.Cross(dir, yukari) * 0.4f), yukari);
        }

        static void Guncelle()
        {
            if (!Application.isPlaying || kam == null) { Temizle(); return; }
            if (--bekle > 0) return;
            var once = RenderTexture.active;
            RenderTexture.active = rt;
            tuval.ReadPixels(new Rect(0, 0, Kare, Kare), yon * Kare, 0);
            RenderTexture.active = once;
            yon++;
            if (yon < 4) { Yerles(); bekle = 3; return; }
            tuval.Apply();
            string klasor = Path.GetFullPath(Path.Combine(Application.dataPath, "..", "KuryeOnizleme"));
            Directory.CreateDirectory(klasor);
            string yol = Path.Combine(klasor, "kurye_marka.png");
            File.WriteAllBytes(yol, tuval.EncodeToPNG());
            Debug.Log("Kurye Tycoon: kurye marka yakın çekimi yazıldı: " + yol);
            Temizle();
        }

        static void Temizle()
        {
            EditorApplication.update -= Guncelle;
            if (kok != null) Object.Destroy(kok);
            if (kam != null) Object.Destroy(kam.gameObject);
            if (isik != null) Object.Destroy(isik.gameObject);
            if (rt != null) { rt.Release(); Object.Destroy(rt); }
            if (tuval != null) Object.Destroy(tuval);
            kok = null; kam = null; isik = null; rt = null; tuval = null;
        }
    }
}
