using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace KuryeTycoon.EditorTools
{
    /// <summary>
    /// u262 / u263: Mac / Windows derlemesinden önce proje ayarını oyunun 3D render ayarına (Resources/Gorsel/KuryeURP) bağlar.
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

        /// <summary>Derlemeden önce çağrılır; dönen işlem derlemeden sonra (finally) çağrılmalı.</summary>
        public static System.Action Hazirla()
        {
            var asset = AssetDatabase.LoadAssetAtPath<UniversalRenderPipelineAsset>(PipelineYol);
            if (asset == null)
            {
                Debug.LogWarning("Kurye Tycoon · derleme: " + PipelineYol + " bulunamadı; proje ayarı değiştirilmedi.");
                return () => { };
            }

            // u263: QualitySettings.renderPipeline ataması proje ayarına yazılmıyordu (u262'de iki derlemede de Editor.log:
            // "1 URP assets included in build - UniversalRP ... Renderer2D"). Kalite seviyeleri artık doğrudan proje ayarı
            // dosyasına (ProjectSettings/QualitySettings.asset, m_QualitySettings[i].customRenderPipeline) yazılır.
            int degisen = 0;
            var qsDosya = AssetDatabase.LoadAllAssetsAtPath("ProjectSettings/QualitySettings.asset");
            if (qsDosya != null && qsDosya.Length > 0 && qsDosya[0] != null)
            {
                var so = new SerializedObject(qsDosya[0]);
                var seviyeler = so.FindProperty("m_QualitySettings");
                if (seviyeler != null && seviyeler.isArray)
                    for (int i = 0; i < seviyeler.arraySize; i++)
                    {
                        var rp = seviyeler.GetArrayElementAtIndex(i).FindPropertyRelative("customRenderPipeline");
                        if (rp == null || rp.objectReferenceValue == asset) continue;
                        rp.objectReferenceValue = asset;
                        degisen++;
                    }
                if (degisen > 0) so.ApplyModifiedPropertiesWithoutUndo();
            }
            var gsDosya = GraphicsSettings.GetGraphicsSettings();
            if (gsDosya != null)
            {
                var so = new SerializedObject(gsDosya);
                var rp = so.FindProperty("m_CustomRenderPipeline");
                if (rp != null && rp.objectReferenceValue != asset)
                {
                    rp.objectReferenceValue = asset;
                    so.ApplyModifiedPropertiesWithoutUndo();
                    degisen++;
                }
            }
            if (degisen > 0) AssetDatabase.SaveAssets();

            // Doğrula: derleme yalnız bunlara bakıyor (URP: kalite seviyeleri + varsayılan render ayarı)
            int eksik = 0;
            for (int i = 0; i < QualitySettings.names.Length; i++)
                if (QualitySettings.GetRenderPipelineAssetAt(i) != asset) eksik++;
            if (eksik > 0)
                Debug.LogError($"Kurye Tycoon · derleme: {eksik} kalite seviyesi hâlâ 3D render ayarını göstermiyor; derlenen oyun siyah ekranda " +
                               "kalabilir. Edit > Project Settings > Quality'de her seviyenin Render Pipeline Asset'ini " + PipelineYol + " yap.");
            else if (degisen > 0)
                Debug.Log("Kurye Tycoon · derleme: proje ayarı (bütün kalite seviyeleri ve varsayılan) 3D render ayarına bağlandı: " + PipelineYol +
                          ". Eskiden 2D ayarı gösteriyordu; derlenen oyun siyah ekranda kalıyordu.");

            var eskiFiltre = asset.upscalingFilter;
            asset.upscalingFilter = UpscalingFilterSelection.STP;
            return () =>
            {
                if (asset != null) asset.upscalingFilter = eskiFiltre;
            };
        }
    }
}
