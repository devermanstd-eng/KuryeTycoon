using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace KuryeTycoon.EditorTools
{
    /// <summary>
    /// u262: Mac / Windows derlemesinden önce proje ayarını oyunun 3D render ayarına (Resources/Gorsel/KuryeURP) bağlar.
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

            bool degisti = false;
            if (GraphicsSettings.defaultRenderPipeline != asset)
            {
                GraphicsSettings.defaultRenderPipeline = asset;
                degisti = true;
            }
            int eski = QualitySettings.GetQualityLevel();
            for (int i = 0; i < QualitySettings.names.Length; i++)
            {
                if (QualitySettings.GetRenderPipelineAssetAt(i) == asset) continue;
                QualitySettings.SetQualityLevel(i, false);
                QualitySettings.renderPipeline = asset;
                degisti = true;
            }
            QualitySettings.SetQualityLevel(eski, false);
            if (degisti)
            {
                AssetDatabase.SaveAssets();
                Debug.Log("Kurye Tycoon · derleme: proje ayarı (bütün kalite seviyeleri) 3D render ayarına bağlandı: " + PipelineYol +
                          ". Eskiden 2D ayarı gösteriyordu; derlenen oyun siyah ekranda kalıyordu.");
            }

            var eskiFiltre = asset.upscalingFilter;
            asset.upscalingFilter = UpscalingFilterSelection.STP;
            return () =>
            {
                if (asset != null) asset.upscalingFilter = eskiFiltre;
            };
        }
    }
}
