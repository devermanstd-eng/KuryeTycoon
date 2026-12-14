using UnityEditor;
using UnityEngine;

namespace KuryeTycoon.EditorTools
{
    /// <summary>
    /// Resources/UI altındaki arayüz görselleri (Grease Pencil simgeleri ve panel çerçeveleri) için içe aktarma ayarı:
    /// kenarları kaymasın (Clamp), bulanıklaşmasın (mipmap yok), renkleri bozulmasın (sıkıştırma yok).
    /// </summary>
    public class ArayuzDokuAyari : AssetPostprocessor
    {
        void OnPreprocessTexture()
        {
            var p = assetPath.Replace('\\', '/');
            if (!p.Contains("/Resources/UI/")) return;
            var ti = (TextureImporter)assetImporter;
            ti.textureType = TextureImporterType.Default;
            ti.alphaIsTransparency = true;
            ti.mipmapEnabled = false;
            ti.wrapMode = TextureWrapMode.Clamp;
            ti.filterMode = FilterMode.Bilinear;
            ti.npotScale = TextureImporterNPOTScale.None;
            ti.textureCompression = TextureImporterCompression.Uncompressed;
            ti.isReadable = false;
            // Ayarlar sahnesi 16:9'dan geniş çizilir (2400×1080): varsayılan 2048 sınırı resmi küçültüp bulandırmasın
            if (p.Contains("/Resources/UI/Ayarlar/")) ti.maxTextureSize = 4096;
            // Takvimlerin aylık resimleri (tek set: UI/Takvim/ay_NN; Kayıtlar sahnesindeki ışıklı kopyası takvim_NN) ekranda
            // kaynağının 1/2–1/6'sı boyunda görünür: mipmap'siz küçültme tırtıklı ve "piksel piksel" duruyordu
            if (p.Contains("/Resources/UI/Takvim/") || p.Contains("/Resources/UI/Kayitlar/takvim_"))
            {
                ti.mipmapEnabled = true;
                ti.filterMode = FilterMode.Trilinear;
            }
        }
    }
}
