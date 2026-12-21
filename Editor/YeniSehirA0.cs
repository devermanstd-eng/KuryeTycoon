using System.Collections.Generic;
using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;

namespace KuryeTycoon.EditorTools
{
    /// <summary>
    /// u336. Yeni şehir A0 (YENI_SEHIR.md): GarajToon.shader'ın Blender'daki hedef görüntüyle karşılaştırılması.
    /// Önce Blender: YeniSehirOnizleme/doga_istek.txt içine "a0" yazılıp "Arayüz eşyalarını üret" (kurulum_form.py >
    /// a0_disa_aktar). Bu, YeniSehirOnizleme/doga_a0_blender.png'yi ve YeniSehirTest/a0_kiyi.fbx + a0_sahne.json'u yazar
    /// (YeniSehirTest depoya girmez: .gitignore).
    /// Bu menü KAYDEDİLMEYEN yeni bir sahne açar (açık sahnede kaydedilmemiş değişiklik varsa önce sorar). Modeli GarajToon
    /// malzemeleriyle kurar; Blender'daki kamera, güneş ve gökle çizer: YeniSehirOnizleme/doga_a0_unity.png. Oyun sahnesine
    /// ve dosyalarına dokunmaz.
    /// </summary>
    [InitializeOnLoad]
    public static class YeniSehirA0
    {
        // Menü görünmeyen editörler için (u325'te Blender alt menüsüne eklenen öğe görünmemişti): YeniSehirTest/a0_calistir.txt
        // varsa derlemeden sonra bir kez çalışır ve dosya silinir.
        static YeniSehirA0()
        {
            EditorApplication.delayCall += () =>
            {
                // u334: boş şehir ayarı (YeniSehirTest/bos_sehir.txt: "ac" ya da "kapat"; "yesil", "tam", u362 "yeni" önekiyle öbürleri)
                string bos = Path.Combine(Kok, "YeniSehirTest", "bos_sehir.txt");
                if (File.Exists(bos))
                {
                    string bi = File.ReadAllText(bos);
                    bool ac = bi.Contains("ac");
                    File.Delete(bos);
                    // u362: "yeni ac" / "yeni kapat": C4-3 yeni şehir görüntüsü (YeniSehir.Anahtar)
                    string anahtar = bi.Contains("yeni") ? YeniSehir.Anahtar : bi.Contains("tam") ? "KuryeTycoon.TamBos" : bi.Contains("yesil") ? "KuryeTycoon.YesilSiz" : "KuryeTycoon.BosSehir";
                    PlayerPrefs.SetInt(anahtar, ac ? 1 : 0);
                    PlayerPrefs.Save();
                    Debug.Log(anahtar + ": " + (ac ? "AÇIK" : "kapalı") + ". Oyuna girince geçerli.");
                }
                string istek = Path.Combine(Kok, "YeniSehirTest", "a0_calistir.txt");
                if (!File.Exists(istek) || EditorApplication.isPlayingOrWillChangePlaymode) return;
                string ic = File.ReadAllText(istek);
                if (ic.Contains("temizle"))
                {
                    // A0 deneme sahnesini kapat: boş, kaydedilmemiş yeni sahne (oyun sahne dosyası kullanmaz; Play'de şehir kendini kurar)
                    File.Delete(istek);
                    EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
                    Debug.Log("A0: deneme sahnesi kapatıldı (boş sahne).");
                    return;
                }
                if (!ic.Contains("calistir")) return;   // "iptal" yazan istek dosyası: hiçbir şey yapma
                File.Delete(istek);
                Calistir();
            };
        }

        [System.Serializable]
        class Malzeme
        {
            public string ad;
            public string[] renk;
            public float olcek, esik, kes, benek_olcek, benek_esik;
            public string benek_renk;
            public float[] lineer;
        }

        [System.Serializable]
        class Sahne
        {
            public float lens, sensor;
            public int gen, yuk;
            public float[] gunes_renk, gok_renk, gok_ust, gok_ufuk;
            public float gunes_guc, gok_guc;
            public Malzeme[] malzemeler;
        }

        static string Kok => Path.GetFullPath(Path.Combine(Application.dataPath, "KuryeTycoon"));
        static string Onizleme => Path.GetFullPath(Path.Combine(Application.dataPath, "..", "YeniSehirOnizleme"));

        [MenuItem("Kurye Tycoon/Yeni şehir/Boş şehir: yalnız zemin ve yollar (aç - kapat)")]
        static void BosSehirDegistir()
        {
            bool ac = PlayerPrefs.GetInt("KuryeTycoon.BosSehir", 0) == 0;
            PlayerPrefs.SetInt("KuryeTycoon.BosSehir", ac ? 1 : 0);
            PlayerPrefs.Save();
            Debug.Log("Boş şehir (yalnız zemin ve yollar): " + (ac ? "AÇIK" : "kapalı") + ". Oyuna girince geçerli.");
        }

        // u363: menüde açık olan ayar işaretli görünsün (unutulan deneme ayarı şehri gizliyordu)
        [MenuItem("Kurye Tycoon/Yeni şehir/Boş şehir: yalnız zemin ve yollar (aç - kapat)", true)]
        static bool BosSehirDogrula()
        {
            Menu.SetChecked("Kurye Tycoon/Yeni şehir/Boş şehir: yalnız zemin ve yollar (aç - kapat)", PlayerPrefs.GetInt("KuryeTycoon.BosSehir", 0) == 1);
            return true;
        }

        [MenuItem("Kurye Tycoon/Yeni şehir/Yeşilsiz: çevredeki bütün yeşil kalkar (aç - kapat)")]
        static void YesilsizDegistir()
        {
            bool ac = PlayerPrefs.GetInt("KuryeTycoon.YesilSiz", 0) == 0;
            PlayerPrefs.SetInt("KuryeTycoon.YesilSiz", ac ? 1 : 0);
            PlayerPrefs.Save();
            Debug.Log("Yeşilsiz: " + (ac ? "AÇIK" : "kapalı") + ". Oyuna girince geçerli.");
        }

        [MenuItem("Kurye Tycoon/Yeni şehir/Yeşilsiz: çevredeki bütün yeşil kalkar (aç - kapat)", true)]
        static bool YesilsizDogrula()
        {
            Menu.SetChecked("Kurye Tycoon/Yeni şehir/Yeşilsiz: çevredeki bütün yeşil kalkar (aç - kapat)", PlayerPrefs.GetInt("KuryeTycoon.YesilSiz", 0) == 1);
            return true;
        }

        [MenuItem("Kurye Tycoon/Yeni şehir/Tamamen boş: her şey gizli, yalnız düz zemin (aç - kapat)")]
        static void TamBosDegistir()
        {
            bool ac = PlayerPrefs.GetInt("KuryeTycoon.TamBos", 0) == 0;
            PlayerPrefs.SetInt("KuryeTycoon.TamBos", ac ? 1 : 0);
            PlayerPrefs.Save();
            Debug.Log("Tamamen boş: " + (ac ? "AÇIK" : "kapalı") + ".");
        }

        [MenuItem("Kurye Tycoon/Yeni şehir/Tamamen boş: her şey gizli, yalnız düz zemin (aç - kapat)", true)]
        static bool TamBosDogrula()
        {
            Menu.SetChecked("Kurye Tycoon/Yeni şehir/Tamamen boş: her şey gizli, yalnız düz zemin (aç - kapat)", PlayerPrefs.GetInt("KuryeTycoon.TamBos", 0) == 1);
            return true;
        }

        [MenuItem("Kurye Tycoon/Yeni şehir/A0: GarajToon karşılaştırması (Unity çizimi)")]
        static void Calistir()
        {
            string json = Path.Combine(Kok, "YeniSehirTest", "a0_sahne.json");
            const string fbxYol = "Assets/KuryeTycoon/YeniSehirTest/a0_kiyi.fbx";
            if (!File.Exists(json) || AssetDatabase.LoadAssetAtPath<GameObject>(fbxYol) == null)
            {
                EditorUtility.DisplayDialog("A0", "Önce Blender'da A0 sahnesi üretilmeli (YeniSehirOnizleme/doga_istek.txt = a0, sonra Arayüz eşyalarını üret).", "Tamam");
                return;
            }
            if (EditorApplication.isPlaying) { Debug.LogWarning("A0: Play modundan çıkın."); return; }
            if (!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;
            var s = JsonUtility.FromJson<Sahne>(File.ReadAllText(json));
            EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);

            // model ve GarajToon malzemeleri
            var kok = (GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>(fbxYol));
            var shader = Shader.Find("KuryeTycoon/GarajToon");
            if (shader == null) { Debug.LogError("A0: KuryeTycoon/GarajToon bulunamadı"); return; }
            var tablo = new Dictionary<string, Malzeme>();
            foreach (var m in s.malzemeler) tablo[m.ad] = m;
            var yapilan = new Dictionary<string, Material>();
            int eksik = 0;
            foreach (var r in kok.GetComponentsInChildren<Renderer>())
            {
                var ms = r.sharedMaterials;
                for (int i = 0; i < ms.Length; i++)
                {
                    string ad = ms[i] != null ? ms[i].name : "";
                    int nokta = ad.IndexOf('.');
                    if (nokta > 0 && ad.Length - nokta == 4) ad = ad.Substring(0, nokta);   // Blender'ın .001 eki
                    if (!yapilan.TryGetValue(ad, out var mat))
                    {
                        mat = new Material(shader) { name = "A0_" + ad };
                        mat.SetFloat("_Cull", 0f);              // yaprak / ot kartları iki yüzlü (Blender gibi)
                        if (tablo.TryGetValue(ad, out var t)) Uygula(mat, t);
                        else eksik++;
                        yapilan[ad] = mat;
                    }
                    ms[i] = mat;
                }
                r.sharedMaterials = ms;
                r.shadowCastingMode = ShadowCastingMode.TwoSided;
            }

            // kamera, hedef, güneş: FBX'teki boş nesneler (eksen dönüşümü içe aktarmada yapıldı)
            Transform Bul(string ad)
            {
                foreach (var t in kok.GetComponentsInChildren<Transform>()) if (t.name == ad) return t;
                return null;
            }
            var tk = Bul("A0_kamera"); var th = Bul("A0_hedef"); var tg = Bul("A0_gunes_yon");
            if (tk == null || th == null || tg == null) { Debug.LogError("A0: FBX'te kamera / hedef / güneş nesneleri yok"); return; }

            var camGo = new GameObject("A0_Kamera");
            var cam = camGo.AddComponent<Camera>();
            cam.transform.position = tk.position;
            cam.transform.rotation = Quaternion.LookRotation(th.position - tk.position, Vector3.up);
            float yatay = 2f * Mathf.Atan(s.sensor * 0.5f / s.lens);
            cam.fieldOfView = 2f * Mathf.Atan(Mathf.Tan(yatay * 0.5f) * s.yuk / s.gen) * Mathf.Rad2Deg;
            cam.nearClipPlane = 0.1f; cam.farClipPlane = 900f;
            cam.clearFlags = CameraClearFlags.SolidColor;
            cam.backgroundColor = new Color(0f, 0f, 0f, 0f);
            try
            {
                var ek = camGo.AddComponent<UnityEngine.Rendering.Universal.UniversalAdditionalCameraData>();
                ek.renderPostProcessing = false;
                ek.antialiasing = UnityEngine.Rendering.Universal.AntialiasingMode.SubpixelMorphologicalAntiAliasing;
            }
            catch (System.Exception e) { Debug.LogWarning("A0: URP kamera verisi: " + e.Message); }

            var isikGo = new GameObject("A0_Gunes");
            var isik = isikGo.AddComponent<Light>();
            isik.type = LightType.Directional;
            isik.transform.rotation = Quaternion.LookRotation((tg.position - tk.position).normalized);
            isik.color = Lineer(s.gunes_renk);
            isik.intensity = 1.6f;
            isik.shadows = LightShadows.Soft;
            isik.shadowStrength = 1f;
            RenderSettings.sun = isik;
            // üç renkli ortam (oyundaki gibi, Gorsel3D.cs): gök açık mavi, ufuk ılık, yer koyu yeşil-kahve (çimden seken ışık)
            RenderSettings.ambientMode = AmbientMode.Trilight;
            RenderSettings.ambientSkyColor = Lineer(s.gok_renk) * 0.55f;
            RenderSettings.ambientEquatorColor = new Color(0.36f, 0.36f, 0.32f);
            RenderSettings.ambientGroundColor = new Color(0.10f, 0.12f, 0.07f);
            RenderSettings.ambientIntensity = 1f;
            RenderSettings.fog = false;

            // çizim ve gök (saydam yerlere Blender'daki gibi dikey geçiş)
            int W = s.gen, H = s.yuk;
            // URP son kopyada saydamlığı korumuyor: arka plan, siyah ve beyaz zeminle iki çizimin farkından bulunur
            Color[] Ciz(Color zemin)
            {
                cam.backgroundColor = zemin;
                var rt = new RenderTexture(W, H, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { antiAliasing = 4 };
                cam.targetTexture = rt;
                cam.Render();
                var onceki = RenderTexture.active;
                RenderTexture.active = rt;
                var t = new Texture2D(W, H, TextureFormat.RGBA32, false);
                t.ReadPixels(new Rect(0, 0, W, H), 0, 0);
                RenderTexture.active = onceki;
                cam.targetTexture = null;
                rt.Release();
                var p = t.GetPixels();
                Object.DestroyImmediate(t);
                return p;
            }
            // eşikler Blender'daki gibi: kademe ölçüsünün yüzdelikleri (garaj toon_yuzde 20 / 42 / 66)
            foreach (var m in yapilan.Values) m.SetFloat("_IsikGoster", 1f);
            var olc = Ciz(Color.black);
            var ls = new List<float>(W * H / 4);
            for (int k = 0; k < olc.Length; k += 4)
                if (olc[k].r > 0.002f) ls.Add(Mathf.GammaToLinearSpace(olc[k].r));
            ls.Sort();
            float Yuzde(float y) => ls.Count == 0 ? 0f : ls[Mathf.Clamp((int)(ls.Count * y / 100f), 0, ls.Count - 1)];
            float e1 = Yuzde(20f), e2 = Yuzde(42f), e3 = Yuzde(66f);
            foreach (var m in yapilan.Values)
            {
                m.SetFloat("_IsikGoster", 0f);
                m.SetFloat("_Esik1", e1); m.SetFloat("_Esik2", e2); m.SetFloat("_Esik3", e3);
            }
            Debug.Log($"A0: kademe eşikleri (yüzdelik 20/42/66): {e1:F3} {e2:F3} {e3:F3} ({ls.Count} örnek)");
            var siyah = Ciz(Color.black);
            var px = Ciz(Color.white);
            var tex = new Texture2D(W, H, TextureFormat.RGBA32, false);
            Color ust = new Color(s.gok_ust[0], s.gok_ust[1], s.gok_ust[2]), ufuk = new Color(s.gok_ufuk[0], s.gok_ufuk[1], s.gok_ufuk[2]);
            int dolu = 0;
            for (int y = 0; y < H; y++)
            {
                Color gok = Color.Lerp(ufuk, ust, y / (float)(H - 1));       // Texture2D satırları alttan yukarı
                for (int x = 0; x < W; x++)
                {
                    int k = y * W + x;
                    Color b = px[k], k0 = siyah[k];
                    // beyazda c + (1 - a), siyahta c: a = 1 - (beyaz - siyah)
                    float a = Mathf.Clamp01(1f - ((b.r - k0.r) + (b.g - k0.g) + (b.b - k0.b)) / 3f);
                    if (a > 0.5f) dolu++;
                    Color c = a > 0.001f ? k0 / a : Color.black;
                    px[k] = new Color(Mathf.Lerp(gok.r, c.r, a), Mathf.Lerp(gok.g, c.g, a), Mathf.Lerp(gok.b, c.b, a), 1f);
                }
            }
            Debug.Log($"A0: dolu piksel oranı {(float)dolu / (W * H):P0}");
            tex.SetPixels(px);
            tex.Apply();
            Directory.CreateDirectory(Onizleme);
            string cikti = Path.Combine(Onizleme, "doga_a0_unity.png");
            File.WriteAllBytes(cikti, tex.EncodeToPNG());
            Object.DestroyImmediate(tex);
            Debug.Log($"A0: Unity çizimi yazıldı: {cikti} ({yapilan.Count} malzeme, tabloda olmayan {eksik}). Karşılaştır: doga_a0_blender.png");
        }

        static Color Lineer(float[] c) => new Color(c[0], c[1], c[2]).gamma;

        static Color Hex(string h)
        {
            return ColorUtility.TryParseHtmlString(h, out var c) ? c : Color.magenta;
        }

        static void Uygula(Material mat, Malzeme t)
        {
            if (t.renk != null && t.renk.Length > 0)
            {
                mat.SetColor("_BaseColor", Hex(t.renk[0]));
                mat.SetFloat("_Desen", 1f);
                mat.SetColor("_DesenB", Hex(t.renk.Length > 1 ? t.renk[1] : t.renk[0]));
                mat.SetColor("_DesenC", Hex(t.renk.Length > 2 ? t.renk[2] : t.renk[0]));
                mat.SetFloat("_DesenOlcek", t.olcek);
                mat.SetFloat("_DesenEsik", t.esik);
                mat.SetFloat("_DesenKes", Mathf.Max(0.001f, t.kes));
                if (t.benek_olcek > 0f)
                {
                    mat.SetFloat("_Benek", 1f);
                    mat.SetColor("_BenekRenk", Hex(t.benek_renk));
                    mat.SetFloat("_BenekOlcek", t.benek_olcek);
                    mat.SetFloat("_BenekEsik", t.benek_esik);
                }
            }
            else if (t.lineer != null && t.lineer.Length >= 3)
                mat.SetColor("_BaseColor", Lineer(t.lineer));
        }
    }
}
