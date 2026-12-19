using UnityEditor;
using UnityEditor.Rendering;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace KuryeTycoon.EditorTools
{
    /// <summary>
    /// u246: Mac / Windows derlemesinden önce proje ayarını oyunun 3D render ayarına (Resources/Gorsel/KuryeURP) bağlar.
    ///
    /// Sorun (15.12, Mac derlemesi "Made with Unity"den sonra siyah ekranda kalıyordu, ses geliyordu): proje ayarları
    /// (ProjectSettings, depoda değil, her makinede ayrı) kalite seviyelerinde hâlâ ilk kurulumun 2D ayarını
    /// (Assets/Settings/UniversalRP + Renderer2D) gösteriyorsa Unity 6 derlerken yalnız ona bakıp 3D render'ın
    /// kaynaklarını atıyor: SSAO kaynakları, Universal renderer kaynakları, gölge / ek ışık shader varyantları. Oyun açılışta
    /// 3D ayara geçince (Gorsel3D.ApplyPipeline) render kurulamıyor. Player.log: "Couldn't find the required resources for
    /// the ScreenSpaceAmbientOcclusion render feature", sonra her karede "Blitter is already initialized".
    /// Editor.log'da derlemenin kullandığı liste: "N URP assets included in build" (KuryeURP görünmeli).
    ///
    /// Ne yapar: (1) kalite seviyeleri ve varsayılan render ayarı doğrudan proje ayarı dosyasına yazılır (QualitySettings
    /// .renderPipeline ataması dosyaya yazılmıyordu); (2) KuryeURP'nin KuryeDerleme etiketi (meta'da) ve URP'nin "etiketli
    /// render ayarlarını da derlemeye al" ayarı (IncludeAdditionalRPAssets) açılır; (3) URP'nin derleme listesi aynı
    /// fonksiyonla alınıp kontrol edilir. Ayar bu çalıştırmada değiştiyse derleme yapılmaz: Unity derleme listesini oturumda
    /// bir kez hesaplayıp tutuyor (15.12: ayar diskte düzelmişken iki derleme daha 2D listeyle çıktı, Unity'yi kapatıp
    /// açınca düzeldi). Pencere Unity'yi yeniden başlatmayı söyler; bir kez yeterli.
    /// </summary>
    static class DerlemeHazirlik
    {
        const string PipelineYol = "Assets/KuryeTycoon/Resources/Gorsel/KuryeURP.asset";

        const string Etiket = "KuryeDerleme";

        /// <summary>
        /// Derlemeden önce çağrılır. false: derleme yapılmamalı (sebebi pencerede ve Console'da). geriAl derlemeden sonra
        /// (finally) çağrılmalı (derleme süresince açılan STP ölçekleyicisini dosyadaki değerine döndürür).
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

            // 1) Kalite seviyeleri ve varsayılan render ayarı: proje ayarı nesneleri kirli işaretlenip kaydedilir
            bool degisti = false;
            var qsDosya = AssetDatabase.LoadAllAssetsAtPath("ProjectSettings/QualitySettings.asset");
            if (qsDosya != null && qsDosya.Length > 0 && qsDosya[0] != null)
            {
                var so = new SerializedObject(qsDosya[0]);
                var seviyeler = so.FindProperty("m_QualitySettings");
                bool qsDegisti = false;
                if (seviyeler != null && seviyeler.isArray)
                    for (int i = 0; i < seviyeler.arraySize; i++)
                    {
                        var rp = seviyeler.GetArrayElementAtIndex(i).FindPropertyRelative("customRenderPipeline");
                        if (rp == null || rp.objectReferenceValue == asset) continue;
                        rp.objectReferenceValue = asset;
                        qsDegisti = true;
                    }
                if (qsDegisti) { so.ApplyModifiedProperties(); EditorUtility.SetDirty(qsDosya[0]); degisti = true; }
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
                    degisti = true;
                }
            }

            // 2) Ek güvence: URP'nin "etiketle ek render ayarı ekle" ayarı (IncludeAdditionalRPAssets). Derleme,
            //    proje ayarında ne olursa olsun KuryeDerleme etiketli render ayarlarını da listeye alır. Etiket
            //    KuryeURP.asset.meta'da (depoda), ayar URP global ayar dosyasında.
            var etiketler = new System.Collections.Generic.List<string>(AssetDatabase.GetLabels(asset));
            if (!etiketler.Contains(Etiket)) { etiketler.Add(Etiket); AssetDatabase.SetLabels(asset, etiketler.ToArray()); degisti = true; }
            var ekle = GraphicsSettings.GetRenderPipelineSettings<IncludeAdditionalRPAssets>();
            if (ekle != null && (!ekle.includeAssetsByLabel || ekle.labelToInclude != Etiket))
            {
                ekle.includeAssetsByLabel = true;
                ekle.labelToInclude = Etiket;
                degisti = true;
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
                EditorUtility.DisplayDialog("Derleme", "Oyunun 3D render ayarı derlemeye girmiyor; derleme yapılmadı (oyun siyah ekranda kalırdı). " +
                                            "Ayrıntı ve elle yapılacak ayar Console'da.", "Tamam");
                return false;
            }
            if (degisti)
            {
                Debug.LogWarning("Kurye Tycoon · derleme: proje ayarı 3D render ayarına (KuryeURP) bağlandı ve kaydedildi. Unity derleme listesini " +
                                 "oturum başında hesaplayıp tutuyor: Unity'yi kapatıp açtıktan sonra derle (bir kez yeterli). Bu derleme yapılmadı.");
                EditorUtility.DisplayDialog("Derleme", "Proje ayarı oyunun 3D render ayarına bağlandı (eskiden 2D ayarında kalmıştı; derlenen oyun " +
                                            "siyah ekranda kalırdı).\n\nUnity'yi kapatıp aç (Unity > Quit), sonra derlemeyi tekrar çalıştır. Bir kez yeterli.", "Tamam");
                return false;
            }
            Debug.Log("Kurye Tycoon · derleme: derlemeye girecek render ayarları: " + adlar + "KuryeURP var.");

            // denizhan/yeni-gorunum (u264'ten): yeni görünüm STP ölçekleyicisini oyunda açıyor (GrafikKalitesi); derleme süresince
            // STP açık olsun ki kaynakları derlemeye girsin (isStpUsed), derlemeden sonra dosyadaki değerine döner.
            var eskiFiltre = asset.upscalingFilter;
            asset.upscalingFilter = UpscalingFilterSelection.STP;
            geriAl = () => { if (asset != null) asset.upscalingFilter = eskiFiltre; };
            return true;
        }
    }
}
