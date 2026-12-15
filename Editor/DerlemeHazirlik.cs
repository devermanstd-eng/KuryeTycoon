using UnityEditor;
using UnityEditor.Rendering;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace KuryeTycoon.EditorTools
{
    /// <summary>
    /// u262–u264: Mac / Windows derlemesinden önce proje ayarını oyunun 3D render ayarına (Resources/Gorsel/KuryeURP) bağlar.
    ///
    /// Sorun (15.12, Mac derlemesi "Made with Unity"den sonra siyah ekranda kaldı): proje ayarları (ProjectSettings, depoda
    /// değil) kalite seviyelerinde hâlâ ilk kurulumun 2D ayarını (Assets/Settings/UniversalRP + Renderer2D) gösteriyordu. Oyun
    /// 3D ayara açılışta geçiyor (Gorsel3D.ApplyPipeline), ama Unity 6 derlerken yalnız proje ayarındaki render ayarlarına
    /// bakıp kullanılmayan kaynakları atıyor: ortam gölgesinin (SSAO) kaynakları derlemeye girmedi, oyunda render ayarı
    /// kurulurken SSAO hata verdi, render hiç kurulamadı (Player.log: "Couldn't find the required resources for the
    /// ScreenSpaceAmbientOcclusion render feature", ardından her karede "Blitter is already initialized").
    /// "Kurye Tycoon > 3D Işık ve Gölge Kurulumu" da proje ayarını bağlar, ama render dosyalarını da baştan yazıyor; bu yalnız
    /// bağlar. Derleme süresince STP ölçekleyicisi de açılır (yeni görünüm STP kullanıyor; kaynakları derlemeye girsin),
    /// derlemeden sonra dosyadaki değerine döner.
    /// </summary>
    static class DerlemeHazirlik
    {
        const string PipelineYol = "Assets/KuryeTycoon/Resources/Gorsel/KuryeURP.asset";

        const string Etiket = "KuryeDerleme";

        /// <summary>
        /// Derlemeden önce çağrılır. false: 3D render ayarı derlemeye girmeyecek (derleme yapılmamalı, siyah ekran olur).
        /// geriAl derlemeden sonra (finally) çağrılmalı.
        /// </summary>
        public static bool Hazirla(BuildTarget hedef, out System.Action geriAl)
        {
            geriAl = () => { };
            var asset = AssetDatabase.LoadAssetAtPath<UniversalRenderPipelineAsset>(PipelineYol);
            if (asset == null)
            {
                Debug.LogError("Kurye Tycoon · derleme: " + PipelineYol + " bulunamadı.");
                return false;
            }

            // 1) Kalite seviyeleri ve varsayılan render ayarı (u262 / u263). u263'te bellekte doğru göründü ama derleme yine
            //    diskteki 2D ayarı kullandı: proje ayarı nesneleri kirli işaretlenip kaydedilir.
            var qsDosya = AssetDatabase.LoadAllAssetsAtPath("ProjectSettings/QualitySettings.asset");
            if (qsDosya != null && qsDosya.Length > 0 && qsDosya[0] != null)
            {
                var so = new SerializedObject(qsDosya[0]);
                var seviyeler = so.FindProperty("m_QualitySettings");
                bool degisti = false;
                if (seviyeler != null && seviyeler.isArray)
                    for (int i = 0; i < seviyeler.arraySize; i++)
                    {
                        var rp = seviyeler.GetArrayElementAtIndex(i).FindPropertyRelative("customRenderPipeline");
                        if (rp == null || rp.objectReferenceValue == asset) continue;
                        rp.objectReferenceValue = asset;
                        degisti = true;
                    }
                if (degisti) { so.ApplyModifiedProperties(); EditorUtility.SetDirty(qsDosya[0]); }
            }
            var gsDosya = GraphicsSettings.GetGraphicsSettings();
            if (gsDosya != null)
            {
                var so = new SerializedObject(gsDosya);
                var rp = so.FindProperty("m_CustomRenderPipeline");
                if (rp != null && rp.objectReferenceValue != asset)
                {
                    rp.objectReferenceValue = asset;
                    so.ApplyModifiedProperties();
                    EditorUtility.SetDirty(gsDosya);
                }
            }

            // 2) u264, asıl güvence: URP'nin "etiketle ek render ayarı ekle" ayarı (IncludeAdditionalRPAssets). Derleme,
            //    proje ayarında ne olursa olsun KuryeDerleme etiketli render ayarlarını da listeye alır. Etiket
            //    KuryeURP.asset.meta'da (depoda), ayar URP global ayar dosyasında.
            var etiketler = new System.Collections.Generic.List<string>(AssetDatabase.GetLabels(asset));
            if (!etiketler.Contains(Etiket)) { etiketler.Add(Etiket); AssetDatabase.SetLabels(asset, etiketler.ToArray()); }
            var ekle = GraphicsSettings.GetRenderPipelineSettings<IncludeAdditionalRPAssets>();
            if (ekle != null && (!ekle.includeAssetsByLabel || ekle.labelToInclude != Etiket))
            {
                ekle.includeAssetsByLabel = true;
                ekle.labelToInclude = Etiket;
                var genel = GraphicsSettings.GetSettingsForRenderPipeline<UniversalRenderPipeline>();
                if (genel != null) EditorUtility.SetDirty(genel);
            }
            AssetDatabase.SaveAssets();

            // 3) Doğrula: URP'nin derlemede kullanacağı listeyi aynı fonksiyonla al (Editor.log'daki "URP assets included in build")
            var liste = new System.Collections.Generic.List<UniversalRenderPipelineAsset>();
            hedef.TryGetRenderPipelineAssets(liste);
            var adlar = new System.Text.StringBuilder();
            foreach (var a in liste) adlar.Append(a != null ? a.name : "null").Append(", ");
            if (!liste.Contains(asset))
            {
                Debug.LogError("Kurye Tycoon · derleme: 3D render ayarı (KuryeURP) derleme listesine girmedi (liste: " + adlar +
                               "). Derleme yapılmadı; yapılsaydı oyun siyah ekranda kalırdı. Edit > Project Settings > Quality'de " +
                               "her seviyenin Render Pipeline Asset'ini " + PipelineYol + " yapıp File > Save Project, sonra tekrar dene.");
                return false;
            }
            Debug.Log("Kurye Tycoon · derleme: derlemeye girecek render ayarları: " + adlar + "KuryeURP var.");

            var eskiFiltre = asset.upscalingFilter;
            asset.upscalingFilter = UpscalingFilterSelection.STP;   // STP kaynakları derlemeye girsin (isStpUsed)
            geriAl = () =>
            {
                if (asset != null) asset.upscalingFilter = eskiFiltre;
            };
            return true;
        }
    }
}
